---
name: filmcraft-project
description: Use when starting a FilmCraft job, create the .fcproj.
version: 0.0.3
---

# FilmCraft Project Setup

Create a new `.fcproj` headlessly with `filmcraft-cli.exe` (v0.21.0): a Footage bin, imported source media, and a 1920×1080 and/or 1080×1920 sequence, then read it back. This skill does not cut, subtitle, or export. The CLI is not on PATH, so always call it by full path.

## When to use

- "สร้างโปรเจคใหม่ใน FilmCraft" / "เปิดงานใหม่" / start a new clip job.
- Set up a single `.fcproj` with both `Main 16x9` (hermes) and `Short 9x16` (Antigavity) sequences for a team job.
- Keep a `.jsonl` record of how a project was built.

## Steps

1. Check the **source footage folder** (`<footage_dir>`) first for an existing `*.fcproj` (fall back to `C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\` only if the job has no dedicated footage folder). If the job's `.fcproj` exists, reuse it with `--project "<p>" --save`. Do not create a second one.
2. Probe the source read-only and note resolution and fps (use 60 fps for Katy404 OBS footage):
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" probe "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4"
   ```
3. Create the project **in the same folder as the source footage** (`<footage_dir>`) using the helper script. Exit 0 means it was created and verified, 3 means the project already exists, and 1 means the CLI failed. The script also writes `<job>_setup.jsonl` next to the project.
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-project/scripts/new_filmcraft_project.py" \
     --project "<footage_dir>/<job>.fcproj" \
     --media "<footage_dir>/<source>.mp4" \
     --format both --fps 60
   ```
   Always use one `.fcproj` with both sequences (`Main 16x9` and `Short 9x16`); editors take turns (`Main 16x9` first, and start `Short 9x16` only when the user orders it) rather than splitting into two project files.
4. Or create the project by hand. Write a `.jsonl` file with one `{"id","params"}` per line (`#` comments are allowed), then run it. Every output line must show `"ok":true`.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" run "<setup>.jsonl" --save-as "<new>.fcproj" --compact
   ```
5. Activate the sequence that the next editor needs. Export uses the active sequence.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec sequence.open item=<seqId> --project "<p>.fcproj" --save
   ```
6. Show the project so the user can watch the edit; every later edit goes through this window:
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-thai-subtitles/scripts/filmcraft_control.py" launch --project "<p>.fcproj"
   ```
7. Report the path, the item ids, and the sequence settings to the channel in Thai.

### Command reference

- `exec file.newProject name=X --save-as "P.fcproj"`: empty project (optional when running headless)
- `exec file.newBin name=Footage` returns `{"bin":1}`. The first bin in a new project is id 1.
- `exec file.import '{"paths":["C:/a.mp4"],"bin":1}'` returns `{"errors":[],"items":[n]}`
- `exec file.newSequence name="Main 16x9" width=1920 height=1080 fps=60`. Defaults are 1920×1080, 23.976 fps, 3V/3A.
- `exec file.newSequence name="Short 9x16" width=1080 height=1920 fps=60`
- `exec file.templates`, `exec file.newProjectFromTemplate template=<name|path>`
- `export --list-presets YouTube` lists "YouTube 1080p Full HD" and "YouTube Shorts 1080×1920".

## Verify

```bash
"/c/Program Files/FilmCraft/filmcraft-cli.exe" inspect sequence --project "<p>.fcproj" --compact
"/c/Program Files/FilmCraft/filmcraft-cli.exe" inspect project  --project "<p>.fcproj" --compact
```

The check passes when `settings.width`, `height`, and `frame_rate` match the format (1920/1080/60 or 1080/1920/60) and the project lists the Footage bin with the imported item(s) and every expected sequence. To check the frame size, use `render --seconds 0 --out "<qc>/f.png" --scale 0.25`. The frame is black until clips are placed.

## Pitfalls

- **`--save-as` silently overwrites** an existing `.fcproj`. In a test it replaced a full project with one empty bin. Always check first. The script refuses with exit 3.
- **The project name is the file stem**, not `file.newProject name=`. Choose the file name that you want to show.
- `--project` on a missing file exits 1 (`os error 2`) and does not create the file. Use `--save-as` for a new project.
- `file.importDemoFootage` ignores bins and puts the item in the root. Pass `"bin"` to `file.import` explicitly.
- `exec sequence.open` prints `null` when it succeeds. Confirm with `inspect sequence`.
- Allow one writer per `.fcproj`. Headless `--save` runs take turns, but two agents can still overwrite each other's edits.
- FilmCraft references media in place. Leave the source files in `input\` untouched.
- **Do not save headlessly to a project that is open in the FilmCraft app.** The app keeps its own copy in memory, and its next save overwrites your change. Find which project is open from the command line of the `filmcraft.exe` process (`Win32_Process`). Real jobs can be on `G:\My Drive\FilmCraft\<channel>\<date>\`. Read-only `inspect` is safe. To write, first have the user save and close the app, or use `--bridge`. `--bridge` works only when the app was started with `--control PORT` and env `FILMCRAFT_CONTROL_TOKEN` (64 hex). Use `filmcraft_control.py` in `filmcraft-thai-subtitles` to start it that way.
- **Count project items by `type` before you act on a number the user gives.** The item count in the Project panel adds `Movie` (source clips) and `Sequence` entries together, so 12 clips plus 12 sequences shows as 24. When the user's number does not match `inspect project`, list the items by type and ask before you delete anything. A misread count once deleted work that then had to be restored.
- **Delete project items only after a backup and a dry run.** Copy the `.fcproj` to `projects\backup\<name>_before_<action>_<HHMMSS>.fcproj`. Run `exec project.delete '{"items":[ids]}' --save` on a scratch copy, and confirm `inspect project` and `captions.list` on the sequences you keep. Then apply the delete: headless if the app is closed, or `--bridge ... exec project.delete` plus `file.save` if the app is open with `--control`.
- **Restore from a backup only when no app has the project open.** Otherwise the app's copy in memory overwrites the restored file on its next save. The window title shows `– Edited` when the app has unsaved changes. If a save prompt stops `CloseMainWindow`, the user must choose Don't Save. A forced kill also discards unsaved changes. After a forced kill, the next launch shows Recover Unsaved Changes, and the user must choose Discard. Copy the backup back, start the app again, and check the item counts by type.
- **Before each `--bridge` call, check that the controlled app is still running** (`filmcraft_control.py status`). The user may have closed it and opened FilmCraft normally, and a normal launch has no control port (`actively refused`).
