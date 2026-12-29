Apply the [always-on rules](../SKILL.md#always-on-rules) before these steps. Paths are relative to the skill directory.

## Remove subtitle tracks across timelines

Use when the user asks to remove subtitles from the project, not to delete the timelines or standalone SRT files.

1. Follow the live-app, verified-backup and single-writer rules above. If an existing app session has unsaved changes and cannot be controlled through the bridge, ask the user to save and close it; verify the process has actually exited before reopening with control enabled. Never overwrite a live unsaved state with a saved snapshot.
2. Read `inspect project --bridge` and recursively collect every requested `type: Sequence` item's current `item` ID, including sequences inside bins. Count and classify both aspect sets from the current project; do not assume the previous count is still correct.
3. For each target ID, run `sequence.open {"item": <id>}`, then `captions.list`. Delete each requested track using `captions.deleteTrack {"track": <track-id>}` and list again to confirm it is gone. Track IDs and `captions.list` are scoped to the active sequence, so open each sequence immediately before using them. Stop on any error; preserve independent SRT files.
4. Save once through the bridge, then reopen each target sequence and verify `captions.list` shows no tracks in the requested scope. Check `inspect project` reports `dirty:false`, and report the verified counts by aspect and the backup location. Existing exported videos are unchanged and require a fresh export to remove burned-in subtitles.
