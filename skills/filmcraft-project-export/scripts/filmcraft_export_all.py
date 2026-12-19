#!/usr/bin/env python3
"""Export FilmCraft sequences listed in a JSON manifest.

Manifest (UTF-8, JSON array):
  [
    {"sequence": 20, "output": "exports/16x9/clip_16x9.mp4",
     "preset": "YouTube 1080p Full HD"},
    {"sequence": 140, "output": "exports/9x16/clip_9x16.mp4",
     "preset": "YouTube Shorts 1080×1920"}
  ]

Preflight: every listed sequence must exist in the project and have a non-empty
"TH Subs" caption track; nothing is exported otherwise. Exports burn captions
(burnCaptions:true) and normalise loudness to -14 LUFS.

Usage:
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --dry-run
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json

Each export opens its sequence first because `file.exportMedia` renders the
active sequence. Run with --save on `sequence.open` so the choice persists.
Env FILMCRAFT_CLI overrides the CLI path (else PATH, then the default install).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

CLI = os.environ.get("FILMCRAFT_CLI") or shutil.which("filmcraft-cli") or r"C:\Program Files\FilmCraft\filmcraft-cli.exe"
CAPTION_NAME = "TH Subs"
EXPORT_SETTINGS = {"burnCaptions": True, "loudnessLufs": -14}


def run(args):
    print("+", " ".join(args), flush=True)
    r = subprocess.run(
        args, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if r.stdout.strip():
        print(r.stdout.strip()[-1500:], flush=True)
    if r.returncode != 0:
        print(r.stderr.strip()[-1500:], file=sys.stderr, flush=True)
        sys.exit(r.returncode)
    return r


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
    with open(a.manifest, encoding="utf-8") as f:
        entries = json.load(f)
    if a.limit:
        entries = entries[: a.limit]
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

    for i, e in enumerate(entries, 1):
        print(
            f"[{i}/{len(entries)}] seq {e['sequence']} -> {e['output']} "
            f"[{e['preset']}]",
            flush=True,
        )
        if a.dry_run:
            continue
        run(
            [
                CLI, "exec", "sequence.open", f"item={e['sequence']}",
                "--project", a.project, "--save", "--compact",
            ]
        )
        # `filmcraft-cli export --settings` takes ExportSettings, which has no loudnessLufs key;
        # file.exportMedia takes burnCaptions and loudnessLufs as top-level parameters.
        params = {"path": e["output"], "preset": e["preset"], **EXPORT_SETTINGS, "wait": True}
        run(
            [
                CLI, "exec", "file.exportMedia", json.dumps(params, ensure_ascii=False),
                "--project", a.project, "--compact",
            ]
        )
    print("DONE", len(entries), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
