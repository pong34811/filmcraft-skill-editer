#!/usr/bin/env python3
"""Export FilmCraft sequences listed in a JSON manifest.

Manifest (UTF-8, JSON array):
  [
    {"sequence": 20, "output": "export/clip_16x9.mp4",
     "preset": "YouTube 1080p Full HD"},
    {"sequence": 140, "output": "export/clip_9x16.mp4",
     "preset": "YouTube Shorts 1080×1920"}
  ]

Videos go in one flat `export/` folder; SRT sidecars go in `subtitle/` with the
same stem. This script exports video only — write the SRTs in the subtitle step.
Do not leave sidecars inside `export/`.

Preflight: every listed sequence must exist in the project and have a non-empty
"TH Subs" caption track; nothing is exported otherwise. Exports burn captions
(burnCaptions:true) and normalise loudness to -14 LUFS.
After each export it probes the output with ffprobe and rejects a missing/zero-duration file.

When the controlled FilmCraft window already shows the project, captions are
checked and sequences exported in that window, so unsaved edits are included and
the file on disk is not written behind the app's back. Otherwise it runs headless
on the saved file.

Usage:
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --dry-run
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json

Each export names its sequence (`"sequence": <item id>`); nothing is switched or
saved for export. In the open window the caption preflight does switch to each
listed sequence — without saving — and restores the original active sequence.
Env FILMCRAFT_CLI overrides the CLI path (else PATH, then the default install).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "filmcraft-thai-subtitles" / "scripts"))
import filmcraft_control  # noqa: E402  (control port, token and live bridge)

for _s in (sys.stdout, sys.stderr):  # preset names hold × : the Windows console code page does not
    _s.reconfigure(encoding="utf-8", errors="replace")

CLI = os.environ.get("FILMCRAFT_CLI") or shutil.which("filmcraft-cli") or r"C:\Program Files\FilmCraft\filmcraft-cli.exe"
CAPTION_NAME = "TH Subs"
EXPORT_SETTINGS = {"burnCaptions": True, "loudnessLufs": -14}
PORT = int(os.environ.get("FILMCRAFT_CONTROL_PORT", 9876))
FFPROBE = shutil.which("ffprobe")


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


def live_exec(project, *args):
    """Run in the open window; fails if another agent switched it to a different project."""
    return filmcraft_control.live_cli([*args, "--project", project, "--compact"], PORT)


def export_one(live, project, params):
    """Run one export; True only when FilmCraft reports ok and a non-empty file is on disk."""
    args = ["exec", "file.exportMedia", json.dumps(params, ensure_ascii=False)]
    if live:
        r = live_exec(project, *args)
    else:
        cmd = [CLI, *args, "--project", project, "--compact"]
        print("+", " ".join(cmd), flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = r.stdout.strip()
    if out:
        print(out[-1500:], flush=True)
    if r.returncode != 0:
        print((r.stderr.strip() or out)[-1500:], file=sys.stderr, flush=True)
        return False
    try:
        lines = [json.loads(x) for x in out.splitlines() if x.strip().startswith("{")]
    except ValueError:
        lines = []
    bad = [x for x in lines if x.get("ok") is False or x.get("offlineMedia")]
    target = Path(params["path"])
    if not lines or bad or not target.is_file() or target.stat().st_size == 0:
        print(f"EXPORT FAILED: {params['path']} (see FilmCraft output above)", file=sys.stderr, flush=True)
        return False
    dur = probe_duration(target)
    if FFPROBE and (dur is None or dur <= 0):
        print(f"EXPORT FAILED: {params['path']} (missing/zero duration)", file=sys.stderr, flush=True)
        return False
    if not FFPROBE:
        print("WARNING: ffprobe not found; duration not verified", file=sys.stderr, flush=True)
    return True


def sequence_captions(project):
    """{sequence id: {"names": [...], "th_subs_cues": n}} read straight from the .fcproj (read-only)."""
    with open(project, encoding="utf-8-sig") as f:
        doc = json.load(f)
    out = {}
    for key, item in doc["project"]["items"].items():
        kind = item.get("kind")
        if not isinstance(kind, dict) or "Sequence" not in kind:
            continue
        tracks = kind["Sequence"].get("caption_tracks", [])
        mine = [t for t in tracks if t.get("name") == CAPTION_NAME]
        out[int(key)] = {
            "names": [t.get("name") for t in tracks],
            "th_subs_cues": max((len(t.get("captions", [])) for t in mine), default=0),
        }
    return out


def preflight(entries, project):
    caps = sequence_captions(project)
    problems = []
    for e in entries:
        sid = int(e["sequence"])
        if sid not in caps:
            problems.append(f"seq {sid}: not a sequence in {project}")
        elif not caps[sid]["th_subs_cues"]:
            problems.append(
                f"seq {sid}: no cues in a '{CAPTION_NAME}' caption track (has: {caps[sid]['names'] or 'none'})"
            )
    return problems


def manifest_problems(entries, project):
    """Reject malformed entries, outputs that overwrite the project, and duplicate outputs."""
    if not isinstance(entries, list) or not entries:
        return ["manifest must be a non-empty JSON array"]
    problems = []
    seen = {}
    proj = os.path.normcase(os.path.abspath(project))
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict) or not all(k in e for k in ("sequence", "output", "preset")):
            problems.append(f"entry {i}: needs sequence, output and preset")
            continue
        try:
            sid = int(e["sequence"])
        except (TypeError, ValueError):
            problems.append(f"entry {i}: sequence must be an integer")
            continue
        out = str(e["output"])
        key = os.path.normcase(os.path.abspath(out)) if out else ""
        if not key:
            problems.append(f"seq {sid}: empty output path")
        elif key == proj:
            problems.append(f"seq {sid}: output is the project file itself ({out})")
        elif key in seen:
            problems.append(f"seq {sid}: output {out} also used by seq {seen[key]}")
        else:
            seen[key] = sid
    return problems


def live_project():
    """The project shown in the controlled window, or None when the bridge is unavailable."""
    if not filmcraft_control.port_open(PORT):
        return None
    r = filmcraft_control.bridge(PORT, "inspect", "project")
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def live_on(project):
    """True when the controlled FilmCraft window is open on this project."""
    cur = live_project()
    return bool(cur) and filmcraft_control.same(cur.get("path"), project)


def live_preflight(project, entries):
    """Same caption check as preflight(), read from the open window (includes unsaved edits)."""
    problems = []
    cur = live_project()
    if not cur:
        return ["the open FilmCraft window stopped answering"]
    active = cur.get("activeSequence")
    try:
        for e in entries:
            sid = int(e["sequence"])
            o = live_exec(project, "exec", "sequence.open", json.dumps({"item": sid}))
            if o.returncode:
                problems.append(f"seq {sid}: not a sequence in the open project ({o.stderr.strip()})")
                continue
            c = live_exec(project, "exec", "captions.list", "{}")
            try:
                tracks = json.loads(c.stdout).get("tracks", []) if c.returncode == 0 else []
            except ValueError:
                tracks = []
            mine = [t for t in tracks if t.get("name") == CAPTION_NAME]
            if not max((len(t.get("captions", [])) for t in mine), default=0):
                problems.append(
                    f"seq {sid}: no cues in a '{CAPTION_NAME}' caption track "
                    f"(has: {[t.get('name') for t in tracks] or 'none'})"
                )
    finally:
        if active is not None:
            live_exec(project, "exec", "sequence.open", json.dumps({"item": active}))
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    if not (os.path.isfile(CLI) or shutil.which(CLI)):
        print(f"filmcraft-cli not found: {CLI} (set FILMCRAFT_CLI)", file=sys.stderr)
        return 1
    with open(a.manifest, encoding="utf-8-sig") as f:
        try:
            entries = json.load(f)
        except ValueError as e:
            print(f"cannot read manifest {a.manifest}: {e}", file=sys.stderr)
            return 1
    if a.limit and isinstance(entries, list):
        entries = entries[: a.limit]
    problems = manifest_problems(entries, a.project)
    if problems:
        print("REFUSING to export: bad manifest\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    live = live_on(a.project)
    if live:
        problems = live_preflight(a.project, entries)
    else:
        try:
            problems = preflight(entries, a.project)
        except (OSError, ValueError, KeyError) as e:
            print(f"cannot read project captions from {a.project}: {e}", file=sys.stderr)
            return 1
    if problems:
        print(
            f"REFUSING to export: {CAPTION_NAME} missing or empty\n  " + "\n  ".join(problems),
            file=sys.stderr,
        )
        return 1

    print("via the open FilmCraft window" if live else "headless, from the saved project file", flush=True)
    for i, e in enumerate(entries, 1):
        print(
            f"[{i}/{len(entries)}] seq {e['sequence']} -> {e['output']} "
            f"[{e['preset']}]",
            flush=True,
        )
        if a.dry_run:
            continue
        # file.exportMedia takes burnCaptions and loudnessLufs as top-level parameters.
        params = {
            "path": e["output"], "preset": e["preset"], "sequence": int(e["sequence"]),
            "range": "entire", **EXPORT_SETTINGS, "wait": True,
        }
        if not export_one(live, a.project, params):
            return 1
    print("DONE", len(entries), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
