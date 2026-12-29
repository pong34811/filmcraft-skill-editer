"""Close-out check for a multi-clip FilmCraft batch (one .fcproj, N clips x 16:9 + 9:16).

Read-only. Reports, per aspect:
  - exports: MP4 count vs expected, aspect suffix (_16x9 / _9x16) when the files
    share one folder, stale MP4s (older than the project save,
    unless filmcraft_export_all.py verified them against it), zero-byte files,
    a missing tail, unreadable/zero duration, a frame shape that does not match the
    suffix, a length that differs from the sequence (ffprobe), and the matching
    sidecar SRT in subtitle/;
    an SRT left in export/ is an open item
  - subtitle/: cue count, files with no cue, cues shorter than --min-dur, cues starting with "ๆ"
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
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

import export_state

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
ASPECT = re.compile(r"(?<![0-9A-Za-z])(16x9|9x16)(?![0-9A-Za-z])", re.I)
FFPROBE = shutil.which("ffprobe")
TPS = 254_016_000_000  # FilmCraft ticks per second
LENGTH_TOLERANCE = 0.1  # seconds; AAC padding adds up to about 0.03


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


def cut_off(path):
    """True when the last top-level MP4 box runs past the end of the file (interrupted copy or export)."""
    size, pos = os.path.getsize(path), 0
    with open(path, "rb") as f:
        while pos < size:
            f.seek(pos)
            head = f.read(16)
            box = int.from_bytes(head[:4], "big")
            if box == 1:
                box = int.from_bytes(head[8:16], "big")
            elif box == 0:  # "until the end of the file"
                return False
            if box < 8:  # not a box: leave the verdict to ffprobe
                return False
            pos += box
    return pos > size


def probe_video(path):
    """{seconds, width, height} from ffprobe, or None when the file is unreadable."""
    try:
        r = subprocess.run(
            [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        if r.returncode != 0:
            return None
        info = json.loads(r.stdout)
        video = info["streams"][0]
        return {"seconds": float(info["format"]["duration"]), "width": video["width"], "height": video["height"]}
    except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError):
        return None


PREFIX_RE = re.compile(r"^(?:9x16|16x9)\s+\d{2,3}\s+")
FORBIDDEN_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
LEGACY_NAMES = {"Main 16x9", "Short 9x16"}
FINAL_RE = re.compile(r"_(?:16x9|9x16)_final$")


def export_seconds(sequence):
    """Length FilmCraft exports: up to the last item on any track, even a disabled one, or the in/out range."""
    items = [i for kind in ("video_tracks", "audio_tracks") for t in sequence.get(kind) or [] for i in t["items"]]
    items += [c for t in sequence.get("caption_tracks") or [] for c in t["captions"]]
    end = sequence.get("mark_out") or max((i["start"] + i["duration"] for i in items), default=0)
    return (end - (sequence.get("mark_in") or 0)) / TPS


def project_sequences(project):
    """{sequence id: {name, width, height, seconds}} from the saved .fcproj (read-only)."""
    try:
        with open(project, encoding="utf-8-sig") as f:
            doc = json.load(f)
    except (OSError, ValueError, KeyError):
        return {}
    out = {}
    for key, item in doc.get("project", {}).get("items", {}).items():
        kind = item.get("kind")
        if not isinstance(kind, dict) or "Sequence" not in kind:
            continue
        st = kind["Sequence"].get("settings", {}) or {}
        out[int(key)] = {
            "name": item.get("name") or "",
            "width": st.get("width"),
            "height": st.get("height"),
            "seconds": export_seconds(kind["Sequence"]),
        }
    return out


def timeline_base(name):
    """Strip a leading 9x16/16x9 NN prefix and Windows-forbidden characters."""
    b = PREFIX_RE.sub("", name or "")
    b = FORBIDDEN_RE.sub("", b)
    return b.strip().rstrip(" .") or None


def name_key(stem):
    """Comparison key; Katy404_Day56_16x9_final equals katy404_day56_16x9_final and TeamTest equals team_test.

    A separator between two digits stays, so day1_11 and day11_1 are different jobs.
    """
    stem = stem.lower()
    if not FINAL_RE.search(stem):
        return stem
    return re.sub(r"(?<!\d)_|_(?!\d)", "", re.sub(r"[ _-]+", "_", stem))


def expected_stems(project):
    """{aspect: [(seq id, MP4 stem, Timeline name)]} plus the Main 16x9 / Short 9x16 sequences.

    Those two are named after the project file: <project without _vN>_<aspect>_final.
    """
    seqs = project_sequences(project)
    if not seqs:
        return {}, []
    out = {"16x9": [], "9x16": []}
    legacy = []
    job = re.sub(r"[ _-]v\d+$", "", os.path.splitext(os.path.basename(project))[0], flags=re.I)
    for sid, m in seqs.items():
        w, h = m.get("width") or 0, m.get("height") or 0
        if not w or not h:
            continue
        aspect = "16x9" if w > h else "9x16"
        if m["name"] in LEGACY_NAMES:
            legacy.append((sid, m["name"], aspect))
            out[aspect].append((sid, f"{job}_{aspect}_final", m["name"]))
            continue
        base = timeline_base(m["name"])
        if base:
            out[aspect].append((sid, f"{base}_{aspect}", m["name"]))
    return out, legacy


def check_names(folder, expected, mp4s, srt_dir=None, label="export", mp4_expected=None):
    """Flag MP4/SRT stems that are not the derived Timeline name (or missing one)."""
    if not expected:
        print(f"[{label}] no timeline metadata; name check skipped")
        return 0
    open_items = 0
    stems = {name_key(stem): (sid, stem, name, aspect)
             for aspect, items in expected.items()
             for sid, stem, name in items}
    mp4_stems = {name_key(stem): (sid, stem, name, aspect)
                 for aspect, items in (mp4_expected or expected).items()
                 for sid, stem, name in items}
    present = {name_key(os.path.splitext(f)[0]) for f in mp4s}
    example = next((f"expected e.g. {v[1]}.mp4" for v in mp4_stems.values()), "no Timeline for this folder")
    for f in mp4s:
        if name_key(os.path.splitext(f)[0]) not in mp4_stems:
            open_items += 1
            print(f"  NAME MISMATCH {f}: not a Timeline name ({example})")
    for key, (sid, stem, name, aspect) in mp4_stems.items():
        if key not in present:
            open_items += 1
            print(f"  MISSING NAME {stem}.mp4 (seq {sid}: {name})")
    if srt_dir and os.path.isdir(srt_dir):
        srt_stems = {name_key(os.path.splitext(f)[0]) for f in os.listdir(srt_dir)
                     if f.lower().endswith(".srt")}
        for f in sorted(os.listdir(srt_dir)):
            if f.lower().endswith(".srt") and name_key(os.path.splitext(f)[0]) not in stems:
                open_items += 1
                print(f"  NAME MISMATCH SRT {f}: not a Timeline stem")
        for key, (sid, stem, name, aspect) in stems.items():
            if key not in srt_stems:
                open_items += 1
                print(f"  MISSING NAME SRT {stem}.srt (seq {sid}: {name})")
    return open_items


def check_exports(label, folder, expected, proj_mtime, force_aspect=None, project=None):
    """Check one flat folder (or a legacy single folder); returns open-item count."""
    open_items = 0
    if not folder:
        return 0
    if not os.path.isdir(folder):
        print(f"[{label}] MISSING folder: {folder}")
        return 1
    mp4s = sorted(f for f in os.listdir(folder) if f.lower().endswith(".mp4"))
    counts = {"16x9": 0, "9x16": 0, "?": 0}
    seqs = project_sequences(project) if project else {}
    lengths = {name_key(stem): seqs[sid]["seconds"]
               for items in (expected_stems(project)[0] if project else {}).values() for sid, stem, _ in items}
    print(f"[{label}] {len(mp4s)} MP4 (expected {expected} per aspect) in {folder}")
    for f in mp4s:
        p = os.path.join(folder, f)
        mt = os.path.getmtime(p)
        size = os.path.getsize(p)
        aspect = force_aspect or aspect_of(f) or "?"
        counts[aspect] += 1
        # filmcraft_export_all.py may have checked that a later save left this sequence unchanged.
        stale = mt < proj_mtime and not (project and export_state.verified_for_save(project, p))
        if aspect == "?":
            open_items += 1
            tag = "NO SUFFIX"
        elif stale or size == 0:
            open_items += 1
            tag = "STALE" if stale else ("EMPTY" if size == 0 else "ok")
        elif cut_off(p):
            open_items += 1
            tag = "CUT OFF"
        elif FFPROBE:
            info = probe_video(p)
            want = lengths.get(name_key(os.path.splitext(f)[0]))
            tag = "ok"
            if info is None:
                tag = "NO DURATION"
            elif info["seconds"] <= 0:
                tag = "BAD DURATION"
            elif (info["width"] > info["height"]) != (aspect == "16x9"):
                tag = f"WRONG SHAPE {info['width']}x{info['height']}"
            elif want is not None and abs(info["seconds"] - want) > LENGTH_TOLERANCE:
                tag = f"WRONG LENGTH {info['seconds']:.2f}s, sequence is {want:.2f}s"
            open_items += tag != "ok"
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
        if not cues:
            open_items += 1
            print(f"  EMPTY SRT {f}: no cue found")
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
        print("[WARN] ffprobe not found; MP4 shape and length check skipped")
    n = 0
    expected, legacy = expected_stems(a.project)
    if legacy:
        print("[NAME] named after the project file (<project>_<aspect>_final): " + ", ".join(
            f"seq {sid} {name!r} ({aspect})" for sid, name, aspect in legacy))
    if a.exports:
        mp4s = sorted(f for f in os.listdir(a.exports) if f.lower().endswith(".mp4")) if os.path.isdir(a.exports) else []
        n += check_exports("export", a.exports, a.clips, pm, project=a.project)
        n += check_pairs(a.exports, srt_dir, mp4s)
        n += check_names(a.exports, expected, mp4s, srt_dir, "export")
    else:
        if a.exports16:
            mp4s16 = sorted(f for f in os.listdir(a.exports16) if f.lower().endswith(".mp4")) if os.path.isdir(a.exports16) else []
            n += check_exports("16x9", a.exports16, a.clips, pm, "16x9", a.project)
            n += check_names(a.exports16, expected, mp4s16, srt_dir, "16x9", {"16x9": expected["16x9"]} if expected else {})
        if a.exports9:
            mp4s9 = sorted(f for f in os.listdir(a.exports9) if f.lower().endswith(".mp4")) if os.path.isdir(a.exports9) else []
            n += check_exports("9x16", a.exports9, a.clips, pm, "9x16", a.project)
            n += check_names(a.exports9, expected, mp4s9, srt_dir, "9x16", {"9x16": expected["9x16"]} if expected else {})
    if srt_dir and not os.path.isdir(srt_dir):
        print(f"[SRT] MISSING folder: {srt_dir}")
        n += 1
    elif srt_dir:
        n += check_srts(srt_dir, [w.strip() for w in a.watch.split(",")], a.min_dur)
    print("OPEN ITEMS:", n if n else "none")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())