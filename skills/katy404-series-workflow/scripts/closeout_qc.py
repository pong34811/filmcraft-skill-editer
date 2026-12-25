#!/usr/bin/env python3
"""Final close-out QC for a day's delivered MP4s (read-only on the inputs).

Per MP4: codecs, size, fps, SAR, duration, container frames, bytes, MD5, integrated
loudness + true peak (ebur128), black segments (blackdetect), and a caption-band strip
PNG (one tile per second, row-major) for visual subtitle/HUD review with vision_analyze.
One video decode per file (blackdetect and strip share it). Black runs touching the very
start or end are fade-from/to-black: up to --allow-edge-black seconds they are reported
separately as black_edges, not failures. Any other black segment fails.

Usage:
  python closeout_qc.py OUT_16x9.mp4 OUT_9x16.mp4 [--compare-dir DIR] [--strip-dir DIR]
         [--lufs -14] [--lufs-tol 0.5] [--max-peak -1.0] [--allow-edge-black 1.0] [--json]
--compare-dir: a folder holding same-named copies (e.g. Shared exports) whose MD5 must match.
Exit: 0 all pass, 1 a check failed, 2 bad input / ffmpeg missing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

# caption band (y, height) per frame height, from the Day 46 bottom margins 0.19 / 0.45 (1056/864; 0.683 is clamped to 0.45; 608/1312 uses top 0.2974/size 46/outline 8)
BANDS = {1080: (740, 240), 1920: (860, 320)}


def md5(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in d.get("streams", []) if s["codec_type"] == "audio"), {})
    return {"vcodec": v.get("codec_name"), "acodec": a.get("codec_name"), "width": v.get("width"),
            "height": v.get("height"), "fps": float(Fraction(v.get("r_frame_rate", "0/1"))),
            "sar": v.get("sample_aspect_ratio"), "frames": int(v.get("nb_frames", 0) or 0),
            "seconds": round(float(d.get("format", {}).get("duration", 0)), 3)}


def analyze(p: Path, info: dict, strip: Path) -> dict:
    w, h = info["width"], info["height"]
    y, bh = BANDS.get(h, (int(h * 0.6), int(h * 0.2)))
    cols = 3 if w > h else 4
    rows = max(1, math.ceil(info["seconds"] / cols))
    tw = 640 if w > h else 540
    fc = (f"[0:v]split[a][b];[a]blackdetect=d=0.1:pix_th=0.10,nullsink;"
          f"[b]fps=1,crop={w}:{bh}:0:{y},scale={tw}:-2,tile={cols}x{rows}[s];"
          f"[0:a]ebur128=peak=true[o]")
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(p), "-filter_complex", fc,
           "-map", "[s]", "-frames:v", "1", str(strip), "-map", "[o]", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    summ = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", summ)
    pk = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf)", summ)
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    return {"lufs": float(i.group(1)) if i else None,
            "true_peak": float(pk.group(1)) if pk and pk.group(1) != "-inf" else None,
            "black": [[float(a), float(b)] for a, b in blacks],
            "strip": str(strip) if strip.is_file() else None,
            "strip_layout": f"{cols} cols x {rows} rows, tile n = second n (row-major), band y={y} h={bh}"}


EDGE_TOL = 0.15  # blackdetect timestamps sit on frame boundaries, not on the container duration


def split_black(black, duration, allow_edge):
    """Split black runs into (edge_fades, real_blacks).

    A run that touches the start (<= EDGE_TOL) or the end (>= duration - EDGE_TOL) and lasts at most
    allow_edge seconds is a fade from/to black. Everything else (an interior black gap, a long black
    stretch, an all-black file) is a real failure.
    """
    edges, bad = [], []
    for s, e in black:
        touches_edge = s <= EDGE_TOL or e >= duration - EDGE_TOL
        if allow_edge > 0 and touches_edge and (e - s) <= allow_edge + 1e-6:
            edges.append([s, e])
        else:
            bad.append([s, e])
    return edges, bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mp4", nargs="+")
    ap.add_argument("--compare-dir")
    ap.add_argument("--strip-dir", default=".")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--lufs-tol", type=float, default=0.5)
    ap.add_argument("--max-peak", type=float, default=-1.0)
    ap.add_argument("--allow-edge-black", type=float, default=1.0,
                    help="seconds of fade-from/to-black allowed at the very start/end (0 = flag every black run)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("ffmpeg/ffprobe not on PATH", file=sys.stderr)
        return 2
    files = [Path(x) for x in a.mp4]
    missing = [str(f) for f in files if not f.is_file()]
    if missing:
        print(f"not found: {missing}", file=sys.stderr)
        return 2
    sd = Path(a.strip_dir)
    sd.mkdir(parents=True, exist_ok=True)
    rows, fails = [], []
    for f in files:
        info = probe(f)
        info.update(file=str(f), bytes=f.stat().st_size, md5=md5(f))
        info.update(analyze(f, info, sd / f"{f.stem}_capband.png"))
        if a.compare_dir:
            c = Path(a.compare_dir) / f.name
            info["copy_md5_match"] = c.is_file() and md5(c) == info["md5"]
            if not info["copy_md5_match"]:
                fails.append(f"{f.name}: MD5 differs from (or missing in) {a.compare_dir}")
        if info["vcodec"] != "h264" or info["acodec"] != "aac":
            fails.append(f"{f.name}: codecs {info['vcodec']}/{info['acodec']}")
        if (info["width"], info["height"]) not in ((1920, 1080), (1080, 1920)):
            fails.append(f"{f.name}: size {info['width']}x{info['height']}")
        if info["lufs"] is None or abs(info["lufs"] - a.lufs) > a.lufs_tol:
            fails.append(f"{f.name}: loudness {info['lufs']} LUFS")
        if info["true_peak"] is None or info["true_peak"] > a.max_peak:
            fails.append(f"{f.name}: true peak {info['true_peak']}")
        info["black_edges"], info["black"] = split_black(info["black"], info["seconds"], a.allow_edge_black)
        if info["black"]:
            fails.append(f"{f.name}: black {info['black']}")
        rows.append(info)
    if len({r["frames"] for r in rows}) > 1:
        fails.append(f"frame counts differ: {[r['frames'] for r in rows]}")
    if a.json:
        print(json.dumps({"files": rows, "fails": fails}, ensure_ascii=False, indent=1))
    else:
        for r in rows:
            print(f"{Path(r['file']).name}: {r['vcodec']}/{r['acodec']} {r['width']}x{r['height']} "
                  f"{r['fps']:g}fps SAR {r['sar']} {r['seconds']}s {r['frames']}f "
                  f"{r['bytes'] / 2**20:.1f} MiB  I={r['lufs']} LUFS TP={r['true_peak']}  "
                  f"black={len(r['black'])}"
                  + (f" edge_fades={r['black_edges']}" if r['black_edges'] else "")
                  + f"  md5={r['md5']}"
                  + (f"  copy_match={r['copy_md5_match']}" if 'copy_md5_match' in r else ""))
            print(f"  strip: {r['strip']} ({r['strip_layout']})")
        print("PASS" if not fails else "FAIL:\n  " + "\n  ".join(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
