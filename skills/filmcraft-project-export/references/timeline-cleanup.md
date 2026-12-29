Apply the [always-on rules](../SKILL.md#always-on-rules) before these steps. Paths are relative to the skill directory.

## Deleting timelines (cleanup)

Use when the request is to remove one or more timelines/sequences from a live project (e.g. drop unused `9x16` versions after the 16:9 edits are finished).

1. Build the target set from the current file, not from a summary. Read the saved `.fcproj` (read-only) to list each sequence's id, name, width×height, and item counts per video/audio track; `inspect project` is enough for ids/names/dimensions. A timeline with one full-length clip is not empty — check clip counts and sources before deleting. Confirm the aspect set by dimensions/name, and re-check immediately before writing because another editor may save.
2. Back up the project next to it (`_backup/<name>_before_delete_<action>_<HHMMSS>.fcproj`) and verify the copy's SHA-256 equals the source.
3. Confirm single writer: the live app is open with `--control <port>`, `inspect project --bridge` reports `dirty:false`, and no other editor is active. If the active sequence is in the delete list, expect the app to switch or close it; record the new `activeSequence` after save.
4. Delete the sequence items with `project.delete` (there is no `sequence.delete` command), params `{"items":[ids]}`, then `file.save`:

```jsonl
{"id":"project.delete","params":{"items":[140,152,164,176,188,200,212,224,236,248]}}
{"id":"file.save","params":{}}
```

Run through `filmcraft-cli run delete.jsonl --bridge 127.0.0.1:9876 --compact` with `FILMCRAFT_CONTROL_TOKEN` exported. Use the current ids from step 1; ids shift after deletions.
5. Verify after save:
   - `inspect project --bridge` shows `dirty:false`, the expected sequence count, and no target ids/names.
   - Diff the saved `.fcproj` before/after: every kept sequence's dimensions, video/audio item counts, V1/V2 counts, and transition counts must be identical; only the target ids should be absent. `scripts/fc_sequence_manifest.py <before> <after>` prints this manifest and diff.
   - Media item count must be unchanged — deleting a sequence should not delete its media.
   - If practical, export or render a 3 s QC of a kept sequence to confirm the saved project still opens and renders.
6. If the manifest shows unintended changes, restore the backup and start over; do not retry a partially saved project.

After saving, if the user reports the app still shows old timelines, compare the app's open `path`/`revision` with the saved file; they may be looking at a stale open instance or an export. Do not re-save or re-edit blindly — reopen the project file and verify.
