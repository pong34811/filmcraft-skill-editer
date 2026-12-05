"""Make a timing-ground-truth test file: insert silent gaps inside running speech.

Speech resumes at an exactly known time after each gap, so any ASR/subtitle
pipeline can be scored on (1) how close a cue starts to each resume point and
(2) whether a cue stays on screen across the silent gap.

Usage: python make_gap_test.py in16k.wav out16k.wav truth.json [--end 95] [--gap 0.8] [--every 7]
Needs numpy (+ stdlib wave). Input must be 16 kHz mono 16-bit.
"""
import argparse
import json
import wave

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("truth")
ap.add_argument("--end", type=float, default=95)
ap.add_argument("--gap", type=float, default=0.8)
ap.add_argument("--every", type=float, default=7)
ap.add_argument("--speech", help="JSON list of allowed cut times (inside words in both ASR models)")
a = ap.parse_args()

with wave.open(a.src) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16)[: int(a.end * sr)]
hop = int(0.02 * sr)
rms = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop).astype(np.float32) ** 2).mean(1))
db = 20 * np.log10(rms + 1)
active = db > np.percentile(db, 30) + 6
cuts, t = [], 2.0
while t < a.end - 2:
    i = int(t / 0.02)
    # insert only where speech is running for 0.3 s on both sides
    win = active[i - 10:i + 10]
    allowed = set(json.load(open(a.speech))) if a.speech else None
    if (round(i * 0.02, 2) in allowed) if allowed is not None else (len(win) == 20 and win.all()):
        cuts.append(round(i * 0.02, 2))
        t += a.every
    else:
        t += 0.1
pieces, truth, shift, prev = [], [], 0.0, 0
silence = np.zeros(int(a.gap * sr), np.int16)
for c in cuts:
    s = int(c * sr)
    pieces += [x[prev:s], silence]
    truth.append({"orig": c, "gap_start": round(c + shift, 3), "resume": round(c + shift + a.gap, 3)})
    shift += a.gap
    prev = s
pieces.append(x[prev:])
with wave.open(a.dst, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(np.concatenate(pieces).tobytes())
json.dump({"gap": a.gap, "points": truth}, open(a.truth, "w"), indent=1)
print(f"{len(truth)} gaps inserted; resume times: {[p['resume'] for p in truth]}")
