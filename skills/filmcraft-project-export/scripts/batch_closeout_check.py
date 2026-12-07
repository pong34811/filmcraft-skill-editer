"""Close-out check for a multi-clip FilmCraft batch (one .fcproj, N clips x 16:9 + 9:16).

Read-only. Reports, per aspect:
  - exports: MP4 count vs expected, and MP4s older than the project file (stale = made
    before the last save, so they miss later subtitle/card edits)
  - SRTs (optional): cue count, cues shorter than --min-dur, cues starting with "ๆ"
    (mai yamok split onto a new line), cues containing --watch words still unconfirmed

Usage:
  python batch_closeout_check.py --project "<job>/<name>.fcproj" --clips 10 \
      --exports16 "<job>/exports/16x9" --exports9 "<job>/exports/9x16" \
      [--srt-dir "<job>/subs"] [--watch Timo,Devia] [--min-dur 0.5]
Exit 0 = nothing open, 1 = open items found, 2 = bad arguments/paths.
"""
import argparse, os, re, sys
from datetime import datetime

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def secs(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt(path):
    with open(path, encoding="utf-8-sig") as f:
        blocks = re.split(r"\n\s*\n", f.read().replace("\r\n", "\n").strip())
    cues = []
    for b in blocks:
        lines = b.split("\n")
        for i, ln in enumerate(lines):
            m = TS.search(ln)
            if m:
                g = m.groups()
                cues.append((secs(*g[:4]), secs(*g[4:]), " ".join(lines[i + 1:]).strip()))
                break
    return cues


def check_exports(label, folder, expected, proj_mtime):
    open_items = 0
    if not folder:
        return 0
    if not os.path.isdir(folder):
        print(f"[{label}] MISSING folder: {folder}")
        return 1
    mp4s = sorted(f for f in os.listdir(folder) if f.lower().endswith(".mp4"))
    print(f"[{label}] {len(mp4s)} MP4 (expected {expected}) in {folder}")
    if len(mp4s) != expected:
        open_items += 1
    for f in mp4s:
        p = os.path.join(folder, f)
        mt = os.path.getmtime(p)
        size = os.path.getsize(p)
        stale = mt < proj_mtime
        if stale or size == 0:
            open_items += 1
        tag = "STALE" if stale else ("EMPTY" if size == 0 else "ok")
        print(f"  {tag:5} {datetime.fromtimestamp(mt):%Y-%m-%d %H:%M}  {size/1048576:8.1f} MB  {f}")
    return open_items


def check_srts(folder, watch, min_dur):
    open_items = 0
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".srt"))
    total = short = 0
    for f in files:
        cues = parse_srt(os.path.join(folder, f))
        total += len(cues)
        s = [c for c in cues if c[1] - c[0] < min_dur]
        short += len(s)
        yamok = [c for c in cues if c[2].startswith("ๆ")]
        hits = [(w, c) for c in cues for w in watch if w and w in c[2]]
        print(f"  {f}: {len(cues)} cues, {len(s)} < {min_dur}s, {len(yamok)} start with ๆ, {len(hits)} watch hits")
        for c in yamok:
            print(f"    ๆ-start {c[0]:.2f}s: {c[2]}")
        for w, c in hits:
            print(f"    watch '{w}' {c[0]:.2f}s: {c[2]}")
        open_items += len(yamok) + len(hits)
    print(f"[SRT] {len(files)} files, {total} cues, {short} shorter than {min_dur}s")
    return open_items + (1 if short else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--clips", type=int, required=True)
    ap.add_argument("--exports16")
    ap.add_argument("--exports9")
    ap.add_argument("--srt-dir")
    ap.add_argument("--watch", default="")
    ap.add_argument("--min-dur", type=float, default=0.5)
    a = ap.parse_args()
    if not os.path.isfile(a.project):
        print(f"project not found: {a.project}")
        return 2
    pm = os.path.getmtime(a.project)
    print(f"project saved {datetime.fromtimestamp(pm):%Y-%m-%d %H:%M}: {a.project}")
    n = check_exports("16x9", a.exports16, a.clips, pm)
    n += check_exports("9x16", a.exports9, a.clips, pm)
    if a.srt_dir:
        if not os.path.isdir(a.srt_dir):
            print(f"SRT folder not found: {a.srt_dir}")
            return 2
        n += check_srts(a.srt_dir, [w.strip() for w in a.watch.split(",")], a.min_dur)
    print("OPEN ITEMS:", n if n else "none")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
