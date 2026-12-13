# AGENTS.md — filmcraft-skill-editer

This repo holds agent skills for editing video with **FilmCraft**: horizontal 16:9 and vertical 9:16 clips for Thai VTuber and gaming channels such as Katy404.

## Layout

```
AGENTS.md              this file: rules for every agent working here
skills/
  <skill-name>/
    SKILL.md           required: frontmatter + steps
    references/        optional: longer notes, command lists
    scripts/           optional: helper scripts (.py, .jsonl templates)
```

- Name each skill folder in lowercase with hyphens, for example `filmcraft-project-setup`.
- Keep one skill for one job. Split a skill when it covers two different jobs.
- **One source of truth:** FilmCraft skills live only in `C:\Users\pc-server\Desktop\filmcraft-skill-editer\skills`. Edit them here. Agent skill folders (`.claude\skills`, `.agents\skills`) must link to this folder with a directory junction, not hold a copy.

## SKILL.md format

```markdown
---
name: filmcraft-project-setup
description: Use when <trigger>. <what it does>.
version: 0.0.1
---

# Title

## When to use
## Steps
## Verify
## Pitfalls
```

- Keep `description` to one line of 60 characters or fewer, in the form "Use when ..., ...".
- Always include `version` in frontmatter (start at `0.0.1` for new skills) and bump it whenever a skill is updated (`0.0.x` patch for fixes/tweaks, `0.x.0` minor for new capabilities).
- Write steps as commands that run, with absolute paths, not as general advice.
- Every skill needs a **Verify** section that says how to confirm the result, such as `inspect`, `probe`, or `render` of a frame.
- Write skills in English. Write any text shown to the user in Thai.

## Tools on this machine

| Tool | Path / name |
|---|---|
| FilmCraft app | `C:\Program Files\FilmCraft\filmcraft.exe` |
| FilmCraft CLI | `C:\Program Files\FilmCraft\filmcraft-cli.exe` (v0.21.0) |
| FilmCraft MCP server | `C:\Users\pc-server\tools\filmcraft-mcp-server`, registered in OpenBot as `filmcraft` |
| Thai speech-to-text | **Descript MCP only** (OpenBot server `descript`, `https://api.descript.com/v2/mcp`) |

Useful CLI commands:

- `filmcraft-cli commands <filter>` — list commands and their params
- `filmcraft-cli describe <id>` — show one command
- `filmcraft-cli run script.jsonl --project p.fcproj --save` — run a batch of commands
- `filmcraft-cli inspect project --project p.fcproj` — read the project back to check it
- `filmcraft-cli probe <media>` — show media info
- `filmcraft-cli export <out> --preset "<name>"` and `export --list-presets` — export a sequence

## Thai subtitles: Descript MCP only

- Turn Thai speech into subtitles with the **Descript MCP only**: `import_media` → `transcribe_audio_video` (language auto-detect; Thai is not in the language list) → `wait_for_job` → `export_transcript` as SRT.
- Do not use FilmCraft `sequence.transcribe` or any other speech-to-text tool.
- Save the SRT to `C:\Users\pc-server\OpenBot\Shared\filmcraft\subs\`, split it into short one-line cues, then import it into FilmCraft with `filmcraft-thai-subtitles`.
- When you import a new SRT to replace one, delete the old caption track; do not only disable it.
- If the Descript tools are missing or fail with a sign-in error, test the `descript` MCP server and ask the user to sign in; do not fall back to another ASR.

## Working rules

- Use absolute paths everywhere. Quote paths that contain spaces or Thai characters.
- Never overwrite source footage. Write a new project, export, or frame to a new path; overwrite only when the user asks.
- Back up the `.fcproj` into `_backup\` inside the job folder (or `C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\backup\` when using Shared) before every edit batch.
- Never treat existing MP4s as current after editing subtitles, overlay cards, or layout: re-export every modified sequence before final QC.
- **Keep job assets in the footage folder:** When an editing job is given from a source footage folder (for example on `G:\My Drive\...` or a specific clip folder), store all related files for that job—`.fcproj` project files, overlay/reference images (รูปภาพประกอบ), `.jsonl` scripts, subtitles, reports, and exports—in that **same footage folder** (or its subfolders if requested), rather than splitting them into `OpenBot\Shared\filmcraft\projects\` or leaving them only in a local cache such as `D:\footage-cache\`. Even when you copy heavy VODs to `D:\footage-cache\` for faster analysis or because FilmCraft hits `os error 1` on Google Drive, always copy the saved `.fcproj` and job outputs back into the ordered footage folder before finishing. Use `C:\Users\pc-server\OpenBot\Shared\filmcraft\` only when no job footage folder is specified.
- Before you create a project, check whether one already exists at that path. Use the existing project and do not create a duplicate.
- Keep one main project file per job. Agents run at the same time, so do not save edits to a project that another agent is editing.
- Re-read any shared file just before you change it.
- After each change, read the result back (`inspect`, `probe`, or a rendered frame) before you report it as done.
- Do not commit secrets, `.fcproj` render caches, or media files to this repo.

## Project format (one project, two sequences)

- One clip (or one multi-clip batch/date, e.g. 10 clips = 20 sequences) = **one `.fcproj` only**, holding a pair of sequences per clip:
  - `Main 16x9` — 1920×1080, 60 fps, preset "YouTube 1080p Full HD"
  - `Short 9x16` — 1080×1920, 60 fps, preset "YouTube Shorts 1080×1920"
- Do not create separate landscape and portrait projects. Do not make 1:1 square sequences.
- Edit sequentially in one `.fcproj`: complete `Main 16x9` first, wait for the user to order `Short 9x16` before starting the vertical edit, then import Thai subtitles into the completed sequence(s).
- Thai subtitles in both sequences: font Mitr Bold, size **56**, one line per cue, ≤14 Thai characters (rules in `filmcraft-thai-subtitles`).

## Team roles (channel filmcraft-edite, updated 2026-12-06)

| Agent | Role |
|---|---|
| claude | lead: brief, assign work, final QC before delivery (aspect ratio, frames, subtitles, −14 LUFS, offline media) |
| hermes | landscape edit: sequence `Main 16x9` and overlay reference cards (mirrored to `Short 9x16` timings) |
| Antigavity | portrait edit: sequence `Short 9x16` |
| chatgpt | Thai subtitles and titles (Descript MCP → SRT → import into both sequences) |
| opencode | build the project, `.jsonl` scripts, import footage, export MP4 of both sequences |

- Edit only your own sequence. Back up the project before you change it.
- Do not save headlessly over a project that is open in the FilmCraft app.
- After the final edit or subtitle change and final MP4 export, `claude` (or an independent reviewer) must run final QC on the delivered MP4s—exporter self-checks do not count as final QC.

The shared work folder is `C:\Users\pc-server\OpenBot\Shared\filmcraft\`, with the subfolders `input`, `projects`, `scripts`, `subs`, `exports\16x9`, `exports\9x16`, and `qc`.

## Git

- The default branch is `main`, and the remote is `https://github.com/pong34811/filmcraft-skill-editer.git`.
- Commit or push only when the user asks.

## LLM Wiki

โฟลเดอร์ `wiki/` คือฐานความรู้ถาวรที่ช่วยให้ agent เข้าใจการทำงานและ skill ใน repo ได้เร็วขึ้น

- `wiki/README.md` — คำอธิบายระบบ wiki
- `wiki/index.md` — ดัชนี skill ทั้งหมดและสถานะ
- เมื่อเพิ่ม skill ใหม่ ให้อัปเดต `wiki/index.md` และ (เสนอ) สร้างหน้าย่อยใน `wiki/skills/`
