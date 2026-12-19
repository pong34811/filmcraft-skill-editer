#!/usr/bin/env python3
"""Print a manifest of sequences in a FilmCraft .fcproj, or diff two projects.

Usage:
  python fc_sequence_manifest.py PROJECT.fcproj
  python fc_sequence_manifest.py BEFORE.fcproj AFTER.fcproj

Reads the .fcproj JSON read-only; never edits the project. Exit code 1 when
a two-project diff finds removals, additions, or changed sequences.
"""
from __future__ import annotations

import json
import sys


def load(path: str) -> dict:
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def sequence_manifest(doc: dict) -> dict[int, dict]:
    items = doc["project"]["items"]
    out: dict[int, dict] = {}
    for key, item in items.items():
        kind = item.get("kind")
        if not isinstance(kind, dict) or "Sequence" not in kind:
            continue
        seq = kind["Sequence"]
        settings = seq.get("settings", {})
        video = [t for t in seq.get("video_tracks", []) if t.get("kind") == "Video"]
        audio = [t for t in seq.get("audio_tracks", []) if t.get("kind") == "Audio"]

        def count_track(index: int) -> int:
            # position (V1, V2...), not track name: real projects rename tracks (e.g. Game Top / VTuber Bottom)
            return len(video[index].get("items", [])) if index < len(video) else 0

        out[int(key)] = {
            "id": int(key),
            "name": item.get("name", ""),
            "width": settings.get("width"),
            "height": settings.get("height"),
            "video_tracks": len(video),
            "audio_tracks": len(audio),
            "video_items": sum(len(t.get("items", [])) for t in video),
            "audio_items": sum(len(t.get("items", [])) for t in audio),
            "v1": count_track(0),
            "v2": count_track(1),
            "transitions": sum(len(t.get("transitions", [])) for t in video),
        }
    return out


def format_row(row: dict) -> str:
    return (
        f"{row['id']:>4}  {row['width']}x{row['height']}  "
        f"V {row['video_items']:>2} (V1 {row['v1']:>2}, V2 {row['v2']:>2})  "
        f"A {row['audio_items']:>2}  tr {row['transitions']:>2}  "
        f"{row['name']}"
    )


def print_manifest(manifest: dict[int, dict]) -> None:
    for seq_id in sorted(manifest):
        print(format_row(manifest[seq_id]))


def diff(before: dict[int, dict], after: dict[int, dict]) -> int:
    removed = sorted(set(before) - set(after))
    added = sorted(set(after) - set(before))
    changed = [
        seq_id
        for seq_id in sorted(set(before) & set(after))
        if before[seq_id] != after[seq_id]
    ]
    if not (removed or added or changed):
        print("No sequence differences.")
        return 0

    if removed:
        print("\nRemoved:")
        for seq_id in removed:
            print("  " + format_row(before[seq_id]))
    if added:
        print("\nAdded:")
        for seq_id in added:
            print("  " + format_row(after[seq_id]))
    if changed:
        print("\nChanged:")
        for seq_id in changed:
            print("  " + format_row(after[seq_id]))
            print("    before: " + format_row(before[seq_id]))
    return 1


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2

    after_path = argv[1]
    before_path = argv[2] if len(argv) == 3 else None
    after = sequence_manifest(load(after_path))
    print_manifest(after)

    if before_path is None:
        return 0
    return diff(sequence_manifest(load(before_path)), after)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
