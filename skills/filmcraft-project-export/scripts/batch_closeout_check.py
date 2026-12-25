"""Close-out check for a multi-clip FilmCraft batch (one .fcproj, N clips x 16:9 + 9:16).

Read-only. Reports, per aspect:
  - exports: MP4 count vs expected, aspect suffix (_16x9 / _9x16) when the files
    share one folder, stale MP4s (older than the project save), zero-byte files,
    unreadable/zero duration (ffprobe), and the matching sidecar SRT in subtitle/;
    an SRT left in export/ is an open item
  - subtitle/: cue count, cues shorter than --min-dur, cues starting with "ๆ"
    (mai yamok split onto a new line), cues containing --watch words still unconfirmed

Usage (current layout: one flat export folder, SRTs in a separate folder):
  python batch_closeout_check.py --project "<job>/<name>.fcproj" --clips 10 \
      --exports "<job>/export" --srt-dir "<job>/subtitle" \
      [--watch Timo,Devia] [--min-dur 0.5]

Legacy layout (separate folders, still supported; SRTs are optional unless
--srt-dir is passed):
  python batch_closeout_check.py --project "<job>/<name>.fcproj" --clips 10 \
      --exports16 "<job>/exports/16x9" --exports9 "<job>/exports/9x16" \
      [--srt-dir "<job>/subs"] [--watch ...] [--min-dur 0.5]

Exit 0 = nothing open, 1 = open items found, 2 = bad arguments/paths.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
ASPECT = re.compile(r"(?<![0-9A-Za-z])(16x9|9x16)(?![0-9A-Za-z])", re.I)
FFPROBE = shutil.which("ffprobe")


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


def aspect_of(name):
    m = ASPECT.search(os.path.splitext(name)[0])
    return m.group(1).lower() if m else None


def probe_duration(path):
    """Seconds from ffprobe, or None when ffprobe is unavailable/unreadable."""
    if not FFPROBE:
        return None
    try:
        r = subprocess.run(
            [FFPROBE, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        if r.returncode != 0:
            return None
        return float(r.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def check_exports(label, folder, expected, proj_mtime, force_aspect=None):
    """Check one flat folder (or a legacy single folder); returns open-item count."""
    open_items = 0
    if not folder:
        return 0
    if not os.path.isdir(folder):
        print(f"[{label}] MISSING folder: {folder}")
        return 1
    mp4s = sorted(f for f in os.listdir(folder) if f.lower().endswith(".mp4"))
    counts = {"16x9": 0, "9x16": 0, "?": 0}
    print(f"[{label}] {len(mp4s)} MP4 (expected {expected}) in {folder}")
    for f in mp4s:
        p = os.path.join(folder, f)
        mt = os.path.getmtime(p)
        size = os.path.getsize(p)
        aspect = force_aspect or aspect_of(f) or "?"
        counts[aspect] += 1
        stale = mt < proj_mtime
        if aspect == "?":
            open_items += 1
            tag = "NO SUFFIX"
        elif stale or size == 0:
            open_items += 1
            tag = "STALE" if stale else ("EMPTY" if size == 0 else "ok")
        elif FFPROBE:
            dur = probe_duration(p)
            if dur is None or dur <= 0:
                open_items += 1
                tag = "NO DURATION" if dur is None else "BAD DURATION"
            else:
                tag = "ok"
        else:
            tag = "ok"
        print(f"  {tag:14} {datetime.fromtimestamp(mt):%Y-%m-%d %H:%M}  {size/1048576:8.1f} MB  {f}")
    for aspect in ((force_aspect,) if force_aspect else ("16x9", "9x16")):
        if counts[aspect] != expected:
            open_items += 1
            print(f"  {aspect}: {counts[aspect]}/{expected} MP4 (expected one per clip)")
    if counts["?"]:
        print(f"  files without a _16x9/_9x16 suffix: {counts['?']}")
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


def check_pairs(folder, srt_dir, mp4s):
    """Every final MP4 needs a same-stem .srt in subtitle/; one left in export/ is an open item."""
    have = set()
    if srt_dir and os.path.isdir(srt_dir):
        have = {f.lower() for f in os.listdir(srt_dir) if f.lower().endswith(".srt")}
    open_items = 0
    for f in mp4s:
        stem = os.path.splitext(f)[0]
        in_srt = stem.lower() + ".srt" in have
        in_export = os.path.isfile(os.path.join(folder, stem + ".srt"))
        if in_srt and in_export:
            open_items += 1
            print(f"  DUPLICATE SRT {stem}.srt in export/ (keep subtitle/ only)")
        elif in_export:
            open_items += 1
            print(f"  SRT IN EXPORT {stem}.srt is in export/, not subtitle/")
        elif not in_srt:
            open_items += 1
            print(f"  NO SRT {stem}.srt for {f}")
    return open_items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--clips", type=int, required=True)
    ap.add_argument("--exports", help="one flat folder with both aspects (_16x9/_9x16)")
    ap.add_argument("--exports16", help="legacy: 16:9 folder only")
    ap.add_argument("--exports9", help="legacy: 9:16 folder only")
    ap.add_argument("--srt-dir", help="folder with .srt sidecars (default: <project dir>/subtitle)")
    ap.add_argument("--watch", default="")
    ap.add_argument("--min-dur", type=float, default=0.5)
    a = ap.parse_args()
    if not os.path.isfile(a.project):
        print(f"project not found: {a.project}")
        return 2
    if a.exports and (a.exports16 or a.exports9):
        print("use either --exports or --exports16/--exports9, not both")
        return 2
    if not a.exports and not (a.exports16 or a.exports9):
        print("need --exports (current layout) or --exports16/--exports9 (legacy)")
        return 2
    legacy = bool(a.exports16 or a.exports9)
    # SRTs are optional in legacy mode; the flat layout requires them in subtitle/.
    srt_dir = None if (legacy and not a.srt_dir) else (
        a.srt_dir or os.path.join(os.path.dirname(os.path.abspath(a.project)), "subtitle"))
    pm = os.path.getmtime(a.project)
    print(f"project saved {datetime.fromtimestamp(pm):%Y-%m-%d %H:%M}: {a.project}")
    if not FFPROBE:
        print("[WARN] ffprobe not found; MP4 duration check skipped")
    n = 0
    if a.exports:
        mp4s = sorted(f for f in os.listdir(a.exports) if f.lower().endswith(".mp4")) if os.path.isdir(a.exports) else []
        n += check_exports("export", a.exports, a.clips, pm)
        n += check_pairs(a.exports, srt_dir, mp4s)
    else:
        if a.exports16:
            n += check_exports("16x9", a.exports16, a.clips, pm, "16x9")
        if a.exports9:
            n += check_exports("9x16", a.exports9, a.clips, pm, "9x16")
    if srt_dir and not os.path.isdir(srt_dir):
        print(f"[SRT] MISSING folder: {srt_dir}")
        n += 1
    elif srt_dir:
        n += check_srts(srt_dir, [w.strip() for w in a.watch.split(",")], a.min_dur)
    print("OPEN ITEMS:", n if n else "none")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())