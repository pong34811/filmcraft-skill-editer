"""Render each clip's EDITED dialogue audio (plan segments concatenated) -> subfix/wav/<id>.wav (16 kHz mono)."""
import json, os, glob
import numpy as np, soundfile as sf

D = os.environ.get("SUBFIX_DIR") or os.getcwd()   # work dir: wav/ tx/ recon/ srt/ qc/
A = os.environ["PLANS_PARENT"]   # folder that holds plans/<id>.json ({id, source_id, segments:[[a,b],...], total_s})
SRC = os.environ["SOURCE_WAV_DIR"]   # <source_id>.wav, 16 kHz mono
SR = 16000
os.makedirs(os.path.join(D, "wav"), exist_ok=True)
cache = {}
for pf in sorted(glob.glob(os.path.join(A, "plans", "*.json"))):
    p = json.load(open(pf, encoding="utf-8"))
    sid = p["source_id"]
    if sid not in cache:
        cache.clear()
        cache[sid] = sf.SoundFile(os.path.join(SRC, sid + ".wav"))
    f = cache[sid]
    parts = []
    for a, b in p["segments"]:
        f.seek(int(round(a * SR)))
        parts.append(f.read(int(round((b - a) * SR)), dtype="float32"))
    x = np.concatenate(parts)
    sf.write(os.path.join(D, "wav", p["id"] + ".wav"), x, SR)
    print(p["id"], round(len(x) / SR, 2), p["total_s"])
