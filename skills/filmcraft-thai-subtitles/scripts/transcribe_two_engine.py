"""Two-engine re-transcription of the EDITED clip audio (both via faster-whisper, batched).
Timing = Silero VAD speech chunks on the edited audio (signal-based, no char-proportional guessing).
Text A = Thai fine-tune CT2 model (env TH_WHISPER_CT2 / --th-model, fallback: medium),
Text B = Whisper large-v3 (or --b-model).
Runs models sequentially to fit inside 4 GB GPUs (e.g. GTX 1650). On CUDA OOM it halves
batch_size and retries down to 1 before falling back to CPU with a WARNING, preserving any
already-completed engine/clip results.
Each engine's text is cached in asr-cache/ by content (see asr_cache.py), so unchanged audio
loads no model. --force transcribes again.
-> tx/<id>.json  {dur, device, compute_type, engine_a, engine_b, model_a, model_b, chunks:[{start,end,a,b,sim}]}"""
import argparse, difflib, gc, glob, hashlib, io, json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
if os.environ.get("GPU_ENV_DIR"):
    sys.path.insert(0, os.environ["GPU_ENV_DIR"])
import gpu_env  # registers pip CUDA/cuDNN DLLs on Windows before CTranslate2 loads
import asr_cache

SR = 16000
# These settings decide the text, so they are part of the cache key.
VAD = dict(threshold=0.45, min_silence_duration_ms=250, max_speech_duration_s=3.5,
           speech_pad_ms=120, min_speech_duration_ms=200)
DECODE = dict(language="th", task="transcribe", beam_size=5, without_timestamps=True,
              condition_on_previous_text=False, no_repeat_ngram_size=6)
FILTER = "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11"


def parse_args():
    ap = argparse.ArgumentParser(description="Two-engine Thai transcription via faster-whisper (GPU-first).")
    ap.add_argument("clip_ids", nargs="*", help="Optional clip IDs (without .wav) to process")
    ap.add_argument("--dir", default=os.environ.get("SUBFIX_DIR") or os.getcwd(),
                    help="Work dir holding wav/ and output tx/ (default: SUBFIX_DIR or cwd)")
    ap.add_argument("--th-model", default=os.environ.get("TH_WHISPER_CT2") or "medium",
                    help="Model A (Thai CT2 path via TH_WHISPER_CT2, or Hugging Face/faster-whisper name)")
    ap.add_argument("--b-model", default=os.environ.get("WHISPER_MODEL_B") or "large-v3",
                    help="Model B (default: large-v3)")
    ap.add_argument("--device", choices=("auto", "cuda", "cpu"), default="auto",
                    help="Inference device (default: auto -> GPU when CUDA DLLs are ready)")
    ap.add_argument("--compute-type", default="auto",
                    help="CTranslate2 compute_type (default: auto -> int8_float16 on <=6GB VRAM, float16 on >6GB, int8 on CPU)")
    ap.add_argument("--batch-size", type=int, default=8,
                    help="Batch size for BatchedInferencePipeline (default: 8, safer on 4GB VRAM)")
    ap.add_argument("--force", action="store_true",
                    help="Transcribe again, ignoring the ASR cache and existing tx/ files")
    return ap.parse_args()


def _is_oom_error(exc):
    msg = str(exc).lower()
    return any(tok in msg for tok in (
        "out of memory",
        "cuda failed with error",
        "cublas_status_alloc_failed",
        "cudnn_status_alloc_failed",
    ))


def read_audio(data):
    return sf.read(io.BytesIO(data), dtype="float32")[0]


def find_speech(x):
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    return [{"start": t["start"] / SR, "end": t["end"] / SR}
            for t in get_speech_timestamps(x, VadOptions(**VAD))]


def local_model(name):
    from faster_whisper.utils import download_model

    return download_model(name, local_files_only=True)


def boost(x):
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
         "-af", FILTER, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
        input=x.astype(np.float32).tobytes(), capture_output=True, check=True,
    )
    y = np.frombuffer(p.stdout, dtype=np.float32)
    return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x) - len(y)))


def norm(t):
    return re.sub(r"[\s\.,!?\"'…ๆ\-]+", "", t)


def _load_pipeline(model_name, device, compute_type):
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    return BatchedInferencePipeline(model=WhisperModel(model_name, device=device, compute_type=compute_type))


def _transcribe_one(pipe, xb, clips, batch_size):
    segs, _ = pipe.transcribe(
        xb, clip_timestamps=clips, batch_size=batch_size, **DECODE,
    )
    out = {}
    for s in segs:
        k = min(range(len(clips)), key=lambda i: abs(clips[i]["start"] - s.start))
        out[k] = (out.get(k, "") + s.text).strip()
    return out


def run_engine(model_name, device, compute_type, batch_size, wav_items):
    """Run one ASR engine sequentially with OOM backoff: halve batch_size on CUDA, then fall back to CPU.

    Returns (results_by_cid, used_device, used_compute_type). Completed clips are preserved across retries.
    """
    results = {}
    used_device = device
    used_compute = compute_type
    cur_batch = max(1, int(batch_size))
    t0 = time.time()
    pipe = None

    # 1. Load model (on CUDA OOM, fall back directly to CPU int8)
    print(f"[asr] loading {model_name} on {used_device} ({used_compute})...", flush=True)
    try:
        pipe = _load_pipeline(model_name, used_device, used_compute)
    except RuntimeError as exc:
        if used_device == "cuda" and _is_oom_error(exc):
            gc.collect()
            print(
                f"WARNING: CUDA out of memory loading {model_name} ({exc}); falling back to CPU (int8).",
                file=sys.stderr, flush=True,
            )
            used_device, used_compute = "cpu", "int8"
            pipe = _load_pipeline(model_name, used_device, used_compute)
        else:
            raise
    t_loaded = time.time()
    print(f"[asr] loaded {model_name} in {t_loaded - t0:.1f}s ({used_device}/{used_compute})", flush=True)

    # 2. Transcribe clips (on CUDA OOM, halve batch_size down to 1, then fall back to CPU for unfinished clips)
    pending = list(wav_items)
    for cid, xb, clips in pending:
        if cid in results:
            continue
        if not clips:
            results[cid] = {}
            continue
        while True:
            try:
                results[cid] = _transcribe_one(pipe, xb, clips, cur_batch)
                break
            except RuntimeError as exc:
                if used_device == "cuda" and _is_oom_error(exc):
                    gc.collect()
                    if cur_batch > 1:
                        next_batch = max(1, cur_batch // 2)
                        print(
                            f"WARNING: CUDA out of memory transcribing {cid} with {model_name} "
                            f"(batch_size={cur_batch}); retrying with batch_size={next_batch}.",
                            file=sys.stderr, flush=True,
                        )
                        cur_batch = next_batch
                        continue
                    print(
                        f"WARNING: CUDA out of memory transcribing {cid} with {model_name} even at batch_size=1; "
                        f"falling back to CPU (int8). Completed clips preserved: {len(results)}.",
                        file=sys.stderr, flush=True,
                    )
                    del pipe
                    pipe = None
                    gc.collect()
                    used_device, used_compute = "cpu", "int8"
                    pipe = _load_pipeline(model_name, used_device, used_compute)
                    continue
                raise

    print(f"[asr] transcribed {model_name} in {time.time() - t_loaded:.1f}s ({used_device}/{used_compute})", flush=True)
    del pipe
    gc.collect()
    return results, used_device, used_compute


def prepare(item):
    """Decode, filter and segment one WAV on its first cache miss."""
    if "audio" not in item:
        x = read_audio(item.pop("data"))
        item.update(dur=len(x) / SR, audio=boost(x))
        item["clips"] = find_speech(item["audio"])
    return item


def transcribe_cached(model, device, compute_type, batch_size, items, folder, force):
    """Return {clip id: {dur, clips, text, device, compute_type}}, loading the model only on a miss."""
    identity = asr_cache.model_identity(model, local_model)
    requested = {"device": device, "compute_type": compute_type}
    versions = asr_cache.versions()
    done, paths = {}, {}
    for item in items:
        cid = item["id"]
        paths[cid] = asr_cache.entry_path(
            folder, audio=item["sha256"], model=identity, versions=versions,
            vad=VAD, decode=DECODE, filter=FILTER, **requested)
        entry = None if force or identity is None else asr_cache.load(paths[cid])
        if entry:
            print(f"[asr] cache hit {cid} {model} ({device}/{compute_type})", flush=True)
            done[cid] = {**entry, **requested}

    todo = [prepare(item) for item in items if item["id"] not in done]
    if not todo:
        return done
    results, used_device, used_compute = run_engine(
        model, device, compute_type, batch_size, [(i["id"], i["audio"], i["clips"]) for i in todo])
    used = {"device": used_device, "compute_type": used_compute}
    # Skip results from a CPU fallback, and from weights that appeared or changed while loading.
    keep = used == requested and identity is not None
    keep = keep and identity == asr_cache.model_identity(model, local_model)
    for item in todo:
        text = results[item["id"]]
        entry = {"dur": item["dur"], "clips": item["clips"],
                 "text": [text.get(i, "") for i in range(len(item["clips"]))]}
        if keep:
            asr_cache.save(paths[item["id"]], entry)
        done[item["id"]] = {**entry, **used}
    return done


def main():
    args = parse_args()
    d = args.dir
    os.makedirs(os.path.join(d, "tx"), exist_ok=True)
    only = set(args.clip_ids)

    device, compute_type, reason = gpu_env.select_device(args.device, args.compute_type)
    if device == "cpu":
        print(f"WARNING: falling back to CPU ({reason}). Transcription will be much slower than GPU.", file=sys.stderr, flush=True)
    else:
        print(f"[asr] {reason}", flush=True)

    if not os.environ.get("TH_WHISPER_CT2") and args.th_model == "medium":
        print(
            "NOTE: TH_WHISPER_CT2 is not set; using faster-whisper 'medium' as Engine A. "
            "Set TH_WHISPER_CT2 to your converted biodatlab/whisper-th-large-v3-combined CT2 dir for the Thai fine-tune.",
            file=sys.stderr,
            flush=True,
        )

    t0 = time.time()
    items = []
    for wf in sorted(glob.glob(os.path.join(d, "wav", "*.wav"))):
        cid = os.path.basename(wf)[:-4]
        if only and cid not in only:
            continue
        out = os.path.join(d, "tx", cid + ".json")
        if os.path.exists(out) and not only and not args.force:
            continue
        with open(wf, "rb") as fh:
            data = fh.read()
        items.append({"id": cid, "out": out, "data": data, "sha256": hashlib.sha256(data).hexdigest()})

    if not items:
        print("NO WORK (no matching wav files)")
        return

    all_a, all_b = (
        transcribe_cached(model, device, compute_type, args.batch_size, items,
                          os.path.join(d, "asr-cache"), args.force)
        for model in (args.th_model, args.b_model))

    for item in items:
        cid, out = item["id"], item["out"]
        A, B = all_a[cid], all_b[cid]
        rows = []
        for c, ta, tb in zip(A["clips"], A["text"], B["text"], strict=True):
            sim = difflib.SequenceMatcher(None, norm(ta), norm(tb)).ratio() if (ta or tb) else 1.0
            rows.append({"start": round(c["start"], 3), "end": round(c["end"], 3), "a": ta, "b": tb, "sim": round(sim, 3)})
        main_engine = B if B["device"] == "cpu" else A
        payload = {
            "id": cid,
            "dur": round(A["dur"], 3),
            "device": main_engine["device"],
            "compute_type": main_engine["compute_type"],
            "engine_a": {"model": args.th_model, "device": A["device"], "compute_type": A["compute_type"]},
            "engine_b": {"model": args.b_model, "device": B["device"], "compute_type": B["compute_type"]},
            "model_a": args.th_model,
            "model_b": args.b_model,
            "chunks": rows,
        }
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=1)
        print(f"{cid} {len(rows)} chunks ({time.time() - t0:.1f}s)", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
