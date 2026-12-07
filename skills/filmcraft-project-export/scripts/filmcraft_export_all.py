#!/usr/bin/env python3
"""Export FilmCraft sequences listed in a JSON manifest.

Manifest (UTF-8, JSON array):
  [
    {"sequence": 20, "output": "exports/16x9/clip_16x9.mp4",
     "preset": "YouTube 1080p Full HD"},
    {"sequence": 140, "output": "exports/9x16/clip_9x16.mp4",
     "preset": "YouTube Shorts 1080×1920"}
  ]

Usage:
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json --dry-run
  python filmcraft_export_all.py --project "G:/.../job.fcproj" \
      --manifest manifest.json

Each export opens its sequence first because `export` writes the active
sequence. Run with --save on `sequence.open` so the choice persists.
"""
import argparse
import json
import subprocess
import sys

CLI = r"C:\Program Files\FilmCraft\filmcraft-cli.exe"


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    with open(a.manifest, encoding="utf-8") as f:
        entries = json.load(f)
    if a.limit:
        entries = entries[: a.limit]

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
        run(
            [
                CLI, "export", e["output"], "--preset", e["preset"],
                "--project", a.project, "--compact",
            ]
        )
    print("DONE", len(entries), flush=True)


if __name__ == "__main__":
    main()
