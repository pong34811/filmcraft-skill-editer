"""Two-engine re-transcription of the EDITED clip audio (both via faster-whisper, batched).
Timing = Silero VAD speech chunks on the edited audio (signal-based, no char-proportional guessing).
Text A = Thai fine-tune CT2 model (env TH_WHISPER_CT2 / --th-model, fallback: medium),
Text B = Whisper large-v3 (or --b-model).
Runs models sequentially to fit inside 4 GB GPUs (e.g. GTX 1650). On CUDA OOM it halves
batch_size and retries down to 1 before falling back to CPU with a WARNING, preserving any
already-completed engine/clip results.
-> tx/<id>.json  {dur, device, compute_type, engine_a, engine_b, model_a, model_b, chunks:[{start,end,a,b,sim}]}"""
import argparse, difflib, gc, glob, json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
if os.environ.get("GPU_ENV_DIR"):
    sys.path.insert(0, os.environ["GPU_ENV_DIR"])
import gpu_env  # registers pip CUDA/cuDNN DLLs on Windows before CTranslate2 loads

SR = 16000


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
    return ap.parse_args()


def _is_oom_error(exc):
    msg = str(exc).lower()
    return any(tok in msg for tok in (
        "out of memory",
        "cuda failed with error",
        "cublas_status_alloc_failed",
        "cudnn_status_alloc_failed",
    ))


def boost(x):
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
         "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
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
        xb, language="th", task="transcribe", clip_timestamps=clips, batch_size=batch_size,
        beam_size=5, without_timestamps=True, condition_on_previous_text=False,
        no_repeat_ngram_size=6,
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

    from faster_whisper.vad import VadOptions, get_speech_timestamps

    t0 = time.time()
    vopt = VadOptions(threshold=0.45, min_silence_duration_ms=250, max_speech_duration_s=3.5,
                      speech_pad_ms=120, min_speech_duration_ms=200)

    wav_items = []
    for wf in sorted(glob.glob(os.path.join(d, "wav", "*.wav"))):
        cid = os.path.basename(wf)[:-4]
        if only and cid not in only:
            continue
        out = os.path.join(d, "tx", cid + ".json")
        if os.path.exists(out) and not only:
            continue
        x, _ = sf.read(wf, dtype="float32")
        xb = boost(x)
        ts = get_speech_timestamps(xb, vopt)
        clips = [{"start": t["start"] / SR, "end": t["end"] / SR} for t in ts]
        wav_items.append((cid, len(x) / SR, xb, clips, out))

    if not wav_items:
        print("NO WORK (no matching wav files)")
        return

    engine_inputs = [(cid, xb, clips) for cid, _dur, xb, clips, _out in wav_items]
    all_a, dev_a, ct_a = run_engine(args.th_model, device, compute_type, args.batch_size, engine_inputs)
    all_b, dev_b, ct_b = run_engine(args.b_model, device, compute_type, args.batch_size, engine_inputs)

    for cid, dur, _xb, clips, out in wav_items:
        A = all_a.get(cid, {})
        B = all_b.get(cid, {})
        rows = []
        for i, c in enumerate(clips):
            ta, tb = A.get(i, ""), B.get(i, "")
            sim = difflib.SequenceMatcher(None, norm(ta), norm(tb)).ratio() if (ta or tb) else 1.0
            rows.append({"start": round(c["start"], 3), "end": round(c["end"], 3), "a": ta, "b": tb, "sim": round(sim, 3)})
        payload = {
            "id": cid,
            "dur": round(dur, 3),
            "device": dev_b if dev_b == "cpu" else dev_a,
            "compute_type": ct_b if dev_b == "cpu" else ct_a,
            "engine_a": {"model": args.th_model, "device": dev_a, "compute_type": ct_a},
            "engine_b": {"model": args.b_model, "device": dev_b, "compute_type": ct_b},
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
