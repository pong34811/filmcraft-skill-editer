"""Check that each SRT cue sits on audible speech (energy-based, no model).

For every cue: fraction of 50 ms frames above the speech threshold inside the
cue, and drift between cue start and the nearest speech onset. Flags cues over
silence (active < 0.35) and starts > 0.4 s away from an onset. This proves the
cue is on sound, NOT that the words are right - still listen to spot-checks.

Usage: python verify_srt_sync.py cues.srt audio16k.wav [--report r.json] [--max-drift 0.4]
Exit 1 when any cue is flagged. Needs numpy + ffmpeg on PATH.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

FRAME = 0.05


def parse(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    out = []
    for m in re.finditer(r"(\d+):(\d\d):(\d\d)[,.](\d{3}) --> (\d+):(\d\d):(\d\d)[,.](\d{3})\s*\n(.+)", text):
        g = list(map(int, m.groups()[:8]))
        out.append(((g[0] * 3600 + g[1] * 60 + g[2]) + g[3] / 1000,
                    (g[4] * 3600 + g[5] * 60 + g[6]) + g[7] / 1000, m.group(9).strip()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt")
    ap.add_argument("wav")
    ap.add_argument("--report")
    ap.add_argument("--max-drift", type=float, default=0.4)
    ap.add_argument("--min-active", type=float, default=0.35)
    a = ap.parse_args()
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.wav, "-af", "highpass=f=100,lowpass=f=4000",
                          "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    n = int(16000 * FRAME)
    frames = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9)
    floor = np.percentile(db, 20)
    active = db > max(floor + 12, -45)
    onsets = np.flatnonzero(active[1:] & ~active[:-1]) * FRAME + FRAME
    rows, bad = [], 0
    for i, (s, e, t) in enumerate(parse(a.srt), 1):
        seg = active[int(s / FRAME): max(int(s / FRAME) + 1, int(e / FRAME))]
        frac = float(seg.mean()) if len(seg) else 0.0
        # speech already running at cue start counts as zero drift
        drift = 0.0 if active[min(int(s / FRAME), len(active) - 1)] else \
            float(np.min(np.abs(onsets - s))) if len(onsets) else 9.9
        flag = [k for k, ok in (("silence", frac >= a.min_active), ("drift", drift <= a.max_drift)) if not ok]
        bad += bool(flag)
        rows.append({"cue": i, "start": round(s, 3), "end": round(e, 3), "text": t,
                     "active": round(frac, 2), "drift": round(drift, 2), "flags": flag})
    if a.report:
        Path(a.report).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in rows:
        if r["flags"]:
            print(f"cue {r['cue']} {r['start']}-{r['end']} {r['flags']} active={r['active']} drift={r['drift']} {r['text']}")
    print(f"{len(rows)} cues, {bad} flagged")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
