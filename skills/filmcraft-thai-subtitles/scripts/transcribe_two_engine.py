"""Two-engine re-transcription of the EDITED clip audio (both via faster-whisper, batched).
Timing = Silero VAD speech chunks on the edited audio (signal-based, no char-proportional guessing).
Text A = biodatlab/whisper-th-large-v3-combined (Thai fine-tune, CT2), Text B = Whisper large-v3.
-> tx/<id>.json  {dur, chunks:[{start,end,a,b,sim}]}"""
import json, os, glob, sys, subprocess, difflib, re, time
import numpy as np, soundfile as sf

D = os.environ.get("SUBFIX_DIR") or os.getcwd()   # work dir: wav/ tx/ recon/ srt/ qc/
SR = 16000
os.makedirs(os.path.join(D, "tx"), exist_ok=True)
only = sys.argv[1:]
try:
    sys.path.insert(0, os.environ.get("GPU_ENV_DIR", ""))
    import gpu_env; gpu_env.setup()   # makes pip CUDA DLLs visible to CTranslate2 on Windows
except ImportError:
    pass
from faster_whisper import WhisperModel, BatchedInferencePipeline
from faster_whisper.vad import VadOptions, get_speech_timestamps

# Convert once: ctranslate2 TransformersConverter("biodatlab/whisper-th-large-v3-combined",
#   copy_files=["tokenizer.json","preprocessor_config.json"]).convert(<dir>, quantization="float16")
TH_MODEL = os.environ["TH_WHISPER_CT2"]


def boost(x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(p.stdout, dtype=np.float32)
    return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x) - len(y)))


def norm(t):
    return re.sub(r"[\s\.,!?\"'…ๆ\-]+", "", t)


T0 = time.time()
ma = BatchedInferencePipeline(model=WhisperModel(TH_MODEL, device="cuda", compute_type="float16"))
mb = BatchedInferencePipeline(model=WhisperModel("large-v3", device="cuda", compute_type="float16"))
print("loaded", round(time.time() - T0), flush=True)
vopt = VadOptions(threshold=0.45, min_silence_duration_ms=250, max_speech_duration_s=3.5,
                  speech_pad_ms=120, min_speech_duration_ms=200)


def run(model, xb, clips):
    segs, _ = model.transcribe(xb, language="th", task="transcribe", clip_timestamps=clips, batch_size=16,
                               beam_size=5, without_timestamps=True, condition_on_previous_text=False,
                               no_repeat_ngram_size=6)
    out = {}
    for s in segs:
        k = min(range(len(clips)), key=lambda i: abs(clips[i]["start"] - s.start))
        out[k] = (out.get(k, "") + s.text).strip()
    return out


for wf in sorted(glob.glob(os.path.join(D, "wav", "*.wav"))):
    cid = os.path.basename(wf)[:-4]
    if only and cid not in only:
        continue
    out = os.path.join(D, "tx", cid + ".json")
    if os.path.exists(out) and not only:
        continue
    x, _ = sf.read(wf, dtype="float32")
    xb = boost(x)
    ts = get_speech_timestamps(xb, vopt)
    clips = [{"start": t["start"] / SR, "end": t["end"] / SR} for t in ts]
    A = run(ma, xb, clips) if clips else {}
    B = run(mb, xb, clips) if clips else {}
    rows = []
    for i, c in enumerate(clips):
        ta, tb = A.get(i, ""), B.get(i, "")
        sim = difflib.SequenceMatcher(None, norm(ta), norm(tb)).ratio() if (ta or tb) else 1.0
        rows.append({"start": round(c["start"], 3), "end": round(c["end"], 3), "a": ta, "b": tb, "sim": round(sim, 3)})
    json.dump({"id": cid, "dur": round(len(x) / SR, 3), "chunks": rows}, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(cid, len(rows), "chunks", round(time.time() - T0), flush=True)
print("DONE")
