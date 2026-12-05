"""Score SRT files against the gap-test ground truth.

For each inserted gap: onset error = |start of the first cue that begins near the
resume point - resume|; 'bleed' = a cue on screen for >= 50% of the silent gap.
Also reports cue count, max glyphs, median duration.

Usage: python score_gap_test.py truth.json name=file.srt [name=file.srt ...]
"""
import json
import re
import statistics as st
import sys
from pathlib import Path

G = re.compile(r"[\u0e00-\u0e7f0-9A-Za-z]")


def parse(p):
    t = Path(p).read_text(encoding="utf-8-sig")
    out = []
    for m in re.finditer(r"(\d+):(\d\d):(\d\d)[,.](\d{3}) --> (\d+):(\d\d):(\d\d)[,.](\d{3})[^\n]*\n(.+)", t):
        g = list(map(int, m.groups()[:8]))
        out.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, m[9].strip()))
    return out


truth = json.load(open(sys.argv[1]))
gap = truth["gap"]
print(f"{'pipeline':28} cues maxch med_dur | onset_med onset_max* within0.2 missed | bleed   (*p90 of matched)")
for arg in sys.argv[2:]:
    name, path = arg.split("=", 1)
    cues = parse(path)
    errs, missed, bleed = [], 0, 0
    for p in truth["points"]:
        r, g0 = p["resume"], p["gap_start"]
        near = [abs(s - r) for s, e, _ in cues if r - 1.0 <= s <= r + 1.5]
        if near:
            errs.append(min(near))
        else:
            missed += 1
        if any(min(e, r) - max(s, g0) >= 0.5 * gap for s, e, _ in cues):
            bleed += 1
    errs.sort()
    n = len(truth["points"])
    print(f"{name:28} {len(cues):4} {max(len(G.findall(t)) for *_, t in cues):5} "
          f"{st.median(e - s for s, e, _ in cues):6.2f}s | "
          f"{(st.median(errs) if errs else 9):8.2f}s {(errs[min(len(errs) - 1, int(.9 * len(errs)))] if errs else 9):8.2f}s "
          f"{sum(x <= .2 for x in errs):4}/{n} {missed:6} | {bleed:2}/{n}")
