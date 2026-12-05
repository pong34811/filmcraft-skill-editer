---
name: filmcraft-project
description: Use when starting a FilmCraft job, create the .fcproj.
---

# FilmCraft Project Setup

Create a new `.fcproj` headlessly with `filmcraft-cli.exe` (v0.21.0): a Footage bin, imported source media, and a 1920×1080 and/or 1080×1920 sequence, then read it back. This skill does not cut, subtitle, or export. The CLI is not on PATH, so always call it by full path.

## When to use

- "สร้างโปรเจคใหม่ใน FilmCraft" / "เปิดงานใหม่" / start a new clip job.
- Set up the 16:9 project (hermes) and the 9:16 project (Antigavity) for a team job.
- Keep a `.jsonl` record of how a project was built.

## Steps

1. Check for an existing project in `C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\` (`*.fcproj`). If the job's file exists, reuse it with `--project "<p>" --save`. Do not create a second one.
2. Probe the source read-only and note resolution and fps (use 60 fps for Katy404 OBS footage):
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" probe "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4"
   ```
3. Create the project with the helper script. Exit 0 means it was created and verified, 3 means the project already exists, and 1 means the CLI failed. The script also writes `<job>_setup.jsonl` next to the project.
   ```bash
   python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-project/scripts/new_filmcraft_project.py" \
     --project "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>_16x9.fcproj" \
     --media "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4" \
     --format 16x9 --fps 60
   ```
   For a team job, run it again with `--format 9x16` into `<job>_9x16.fcproj`, so each editor owns one file. Use `--format both` for a single-editor job.
4. Or create the project by hand. Write a `.jsonl` file with one `{"id","params"}` per line (`#` comments are allowed), then run it. Every output line must show `"ok":true`.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" run "<setup>.jsonl" --save-as "<new>.fcproj" --compact
   ```
5. Activate the sequence that the next editor needs. Export uses the active sequence.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec sequence.open item=<seqId> --project "<p>.fcproj" --save
   ```
6. Report the path, the item ids, and the sequence settings to the channel in Thai.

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
