#!/usr/bin/env python3
"""Export FilmCraft sequences listed in a JSON manifest.

Manifest (UTF-8, JSON array):
  [
    {"sequence": 20, "preset": "YouTube 1080p Full HD"},
    {"sequence": 140, "preset": "YouTube Shorts 1080×1920"}
  ]

Output names are derived: <project folder>/export/<Timeline>_16x9.mp4 or
_9x16.mp4 from the sequence size, stripping a leading "9x16 NN "/"16x9 NN "
and Windows-forbidden characters. Use --out-dir DIR to choose another folder
(names are still derived). Duplicate derived names are refused (no overwrite).
Katy404's "Main 16x9"/"Short 9x16" intermediates keep their manifest "output";
use --explicit-outputs for that old behavior.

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

Headless runs skip a sequence when nothing that decides its MP4 has changed since
this script last exported it (see export_state.py) and can export several at once
with --jobs. The open window always exports everything, one at a time. --force
exports even when unchanged.

Usage:
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --dry-run
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --out-dir _staging
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --jobs 2 [--force]

Each export names its sequence (`"sequence": <item id>`); nothing is switched or
saved for export. In the open window the caption preflight does switch to each
listed sequence — without saving — and restores the original active sequence.
Env FILMCRAFT_CLI overrides the CLI path (else PATH, then the default install).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import export_state

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "filmcraft-thai-subtitles" / "scripts"))
import filmcraft_control  # noqa: E402  (control port, token and live bridge)

for _s in (sys.stdout, sys.stderr):  # preset names hold × : the Windows console code page does not
    _s.reconfigure(encoding="utf-8", errors="replace")

CLI = os.environ.get("FILMCRAFT_CLI") or shutil.which("filmcraft-cli") or r"C:\Program Files\FilmCraft\filmcraft-cli.exe"
CAPTION_NAME = "TH Subs"
EXPORT_SETTINGS = {
    "burnCaptions": True,
    "hardwareEncoding": "auto",
    # Presets ship with GPU rendering off; -2.5 dBTP leaves room for AAC overshoot.
    "settings": {
        "gpuRendering": "auto",
        "effects": {"loudness": {"enabled": True, "target_lufs": -14, "true_peak_dbtp": -2.5}},
    },
}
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


def cli_tools():
    """CLI version and built-in presets for the skip check, or None when unreadable."""
    def ask(*args):
        r = subprocess.run([CLI, *args], capture_output=True, text=True, encoding="utf-8", timeout=60)
        r.check_returncode()
        return r.stdout
    try:
        presets = json.loads(ask("export", "--list-presets", "--compact"))
        return {
            "cli": [ask("--version").strip(), export_state.stamp(shutil.which(CLI) or CLI)],
            # A user's own preset can change without a trace here, so it is never skipped.
            "presets": {p["name"]: {k: v for k, v in p.items() if k != "favorite"}
                        for p in presets if p.get("builtin")},
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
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



PREFIX = re.compile(r"^(?:9x16|16x9)\s+\d{2,3}\s+")
FORBIDDEN = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
LEGACY_NAMES = {"Main 16x9", "Short 9x16"}


def timeline_meta(project):
    """{sequence id: {name, width, height}} from the saved .fcproj (read-only)."""
    with open(project, encoding="utf-8-sig") as f:
        doc = json.load(f)
    out = {}
    for key, item in doc["project"]["items"].items():
        kind = item.get("kind")
        if not isinstance(kind, dict) or "Sequence" not in kind:
            continue
        st = kind["Sequence"].get("settings", {}) or {}
        out[int(key)] = {
            "name": item.get("name") or "",
            "width": st.get("width"),
            "height": st.get("height"),
        }
    return out


def timeline_base(name):
    """Strip a leading 9x16/16x9 NN prefix and Windows-forbidden characters."""
    b = PREFIX.sub("", name or "")
    b = FORBIDDEN.sub("", b)
    return b.strip().rstrip(" .") or None


def derive_output(project, sid, explicit_output=None, out_dir=None):
    """<project folder>/export/<Timeline>_<aspect>.mp4 (or out_dir/<same>).

    Only Katy404's Main 16x9 / Short 9x16 intermediates keep an explicit
    manifest output; every other sequence is renamed from its Timeline name.
    """
    meta = timeline_meta(project)
    if sid not in meta:
        raise ValueError(f"seq {sid}: not a sequence in {project}")
    m = meta[sid]
    w, h = m.get("width") or 0, m.get("height") or 0
    if not w or not h:
        raise ValueError(f"seq {sid}: missing width/height for {m['name']!r}")
    if w == h:
        raise ValueError(f"seq {sid}: square sequence {m['name']!r} has no 16:9/9:16 aspect")
    aspect = "16x9" if w > h else "9x16"
    if m["name"] in LEGACY_NAMES:
        if not explicit_output:
            raise ValueError(
                f"seq {sid}: {m['name']!r} is a Katy404 intermediate name; pass its explicit output"
            )
        return os.path.normpath(explicit_output)
    base = timeline_base(m["name"])
    if not base:
        raise ValueError(f"seq {sid}: name {m['name']!r} has no usable filename")
    if out_dir is None:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(project)), "export")
    return os.path.join(out_dir, f"{base}_{aspect}.mp4")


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


def manifest_problems(entries, project, explicit_outputs=False, out_dir=None):
    """Reject malformed entries, outputs that overwrite the project, and duplicate outputs.

    By default the output name is derived from the Timeline (no overwrite of a
    name the script did not choose). out_dir is the default folder for that
    derived name. --explicit-outputs keeps the old manifest-output behavior
    for Katy404/intermediate names and tests.
    """
    if not isinstance(entries, list) or not entries:
        return ["manifest must be a non-empty JSON array"]
    problems = []
    seen = {}
    proj = os.path.normcase(os.path.abspath(project))
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict) or not all(k in e for k in ("sequence", "preset")):
            extra = ", output" if explicit_outputs else ""
            problems.append(f"entry {i}: needs sequence{extra} and preset")
            continue
        try:
            sid = int(e["sequence"])
        except (TypeError, ValueError):
            problems.append(f"entry {i}: sequence must be an integer")
            continue
        if explicit_outputs:
            out = str(e.get("output") or "")
        else:
            try:
                out = derive_output(project, sid, e.get("output"), out_dir)
            except ValueError as ex:
                problems.append(f"entry {i}: {ex}")
                continue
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


def positive(text):
    n = int(text)
    if n < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--explicit-outputs", action="store_true",
                    help="use manifest output as-is (legacy/intermediate names); default derives names")
    ap.add_argument("--out-dir", default=None,
                    help="folder for derived outputs (default: <project folder>/export); names still from Timeline; ignored with --explicit-outputs")
    ap.add_argument("--jobs", type=positive, default=1,
                    help="sequences to export at once when headless (default: 1)")
    ap.add_argument("--force", action="store_true", help="export unchanged sequences too")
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
    out_dir = os.path.abspath(a.out_dir) if a.out_dir else os.path.join(os.path.dirname(os.path.abspath(a.project)), "export")
    problems = manifest_problems(entries, a.project, a.explicit_outputs, out_dir)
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
    if live and a.jobs > 1:
        print("WARNING: the open window exports one at a time; using --jobs 1", file=sys.stderr, flush=True)
    tools = None if live else cli_tools()
    if not live and not tools:
        print("WARNING: cannot read CLI version/presets; exporting without skipping", file=sys.stderr, flush=True)
    stop = threading.Event()

    def export_entry(i, e):
        """'exported', 'skipped' or 'failed'; None when an earlier failure stopped the batch."""
        if stop.is_set():
            return None
        out = (e["output"] if a.explicit_outputs
               else derive_output(a.project, int(e["sequence"]), e.get("output"), out_dir))
        label = f"[{i}/{len(entries)}] seq {e['sequence']} -> {out} [{e['preset']}]"
        # file.exportMedia takes burnCaptions and hardwareEncoding at top level; the rest goes in settings.
        params = {
            "path": out, "preset": e["preset"], "sequence": int(e["sequence"]),
            "range": "entire", **EXPORT_SETTINGS, "wait": True,
        }

        def inputs():
            return export_state.stamp(a.project), export_state.fingerprint(a.project, params, tools)

        def remember(saved, digest):
            try:
                export_state.record(a.project, out, digest, saved)
            except OSError as ex:
                print(f"WARNING: export state not saved: {ex}", file=sys.stderr, flush=True)

        saved, digest = inputs()
        if not a.force and export_state.is_current(a.project, out, digest) and (probe_duration(out) or 0) > 0:
            print(f"SKIP unchanged {label}", flush=True)
            if not a.dry_run:
                remember(saved, digest)
            return "skipped"
        print(label, flush=True)
        if a.dry_run:
            return "exported"
        if not export_one(live, a.project, params):
            stop.set()
            return "failed"
        # A save or media change during the render leaves it unclear which version was exported.
        if digest and inputs() == (saved, digest):
            remember(saved, digest)
        return "exported"

    with ThreadPoolExecutor(1 if live else a.jobs) as pool:
        results = list(pool.map(export_entry, range(1, len(entries) + 1), entries))
    if stop.is_set():
        print(f"STOPPED: {results.count('failed')} failed, {results.count(None)} not started",
              file=sys.stderr, flush=True)
        return 1
    skipped = results.count("skipped")
    if skipped:
        print(f"{skipped} unchanged, not exported (use --force to export them)", flush=True)
    print("DONE", len(entries), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
