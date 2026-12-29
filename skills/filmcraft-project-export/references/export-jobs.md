# Export: skip unchanged, --jobs, --force

Applies to `filmcraft_export_all.py`, directly or through `fc export`.

| Mode | Skips unchanged | `--jobs N` |
|---|---|---|
| Headless (project not open in the controlled window) | yes | yes, default 1 |
| Open FilmCraft window | never, it may hold unsaved edits | always 1 |

## What counts as unchanged

A sequence is skipped only when all of these match the last scripted export:

- the sequence itself, its captions, and every nested sequence
- each media file it uses: size and modified time
- preset, export settings, output path, CLI version and CLI file
- the MP4 on disk: size, modified time, and a readable duration

Edits to other sequences do not matter. Anything that cannot be checked is
exported again: missing media, proxies, unknown item kinds, the user's own
presets, or a damaged state file. A project saved during a render is not recorded.

Records are kept in `<project folder>/_qc/export-state.json`. Deleting that file
is safe and makes the next run export everything. MP4s exported before v0.14.0
have no record, so the first run exports them all.

## Use --force when

- a system font or GPU driver changed (not tracked)
- media was replaced by a file with the same size and modified time
- you are timing exports

## Choosing --jobs

Each job is a separate FilmCraft process that reads the same saved `.fcproj`
and never writes it. Start with `--jobs 2`. More jobs share one GPU, so check
free GPU memory with `nvidia-smi` first, especially while ASR or Resolve is open.
After a failure no new export starts, running ones finish, and the exit code is 1.
Run the command again to continue with what is left.

## Verify

- `--dry-run` lists what would be exported and prints `SKIP unchanged` for the rest.
- `batch_closeout_check.py` accepts an MP4 older than the project save only when
  this script has checked it against that save. Otherwise it still says `STALE`.
