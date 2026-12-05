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

## SKILL.md format

```markdown
---
name: filmcraft-project-setup
description: Use when <trigger>. <what it does>.
---

# Title

## When to use
## Steps
## Verify
## Pitfalls
```

- Keep `description` to one line of 60 characters or fewer, in the form "Use when ..., ...".
- Write steps as commands that run, with absolute paths, not as general advice.
- Every skill needs a **Verify** section that says how to confirm the result, such as `inspect`, `probe`, or `render` of a frame.
- Write skills in English. Write any text shown to the user in Thai.

## Tools on this machine

| Tool | Path / name |
|---|---|
| FilmCraft app | `C:\Program Files\FilmCraft\filmcraft.exe` |
| FilmCraft CLI | `C:\Program Files\FilmCraft\filmcraft-cli.exe` (v0.21.0) |
| FilmCraft MCP server | `C:\Users\pc-server\tools\filmcraft-mcp-server`, registered in OpenBot as `filmcraft` |
| Thai subtitles | WhisperX, because FilmCraft transcribe supports only `en` or `auto` |

Useful CLI commands:

- `filmcraft-cli commands <filter>` — list commands and their params
- `filmcraft-cli describe <id>` — show one command
- `filmcraft-cli run script.jsonl --project p.fcproj --save` — run a batch of commands
- `filmcraft-cli inspect project --project p.fcproj` — read the project back to check it
- `filmcraft-cli probe <media>` — show media info
- `filmcraft-cli export <out> --preset "<name>"` and `export --list-presets` — export a sequence

## Working rules

- Use absolute paths everywhere. Quote paths that contain spaces or Thai characters.
- Never overwrite source footage. Write a new project, export, or frame to a new path; overwrite only when the user asks.
- Before you create a project, check whether one already exists at that path. Use the existing project and do not create a duplicate.
- Keep one main project file per job. Agents run at the same time, so do not save edits to a project that another agent is editing.
- Re-read any shared file just before you change it.
- After each change, read the result back (`inspect`, `probe`, or a rendered frame) before you report it as done.
- Do not commit secrets, `.fcproj` render caches, or media files to this repo.

## Team roles (channel filmcraft-edite)

| Agent | Role |
|---|---|
| claude | lead: brief, cut list, final QC, delivery |
| opencode | `.jsonl` scripts, import, sequences, batch export |
| hermes | 16:9 edit, 1920×1080, preset "YouTube 1080p Full HD" |
| Antigavity | 9:16 edit, 1080×1920, preset "YouTube Shorts 1080×1920" |
| chatgpt | Thai subtitles (WhisperX → SRT), titles |
| cilne | QC: frames, −14 LUFS, aspect ratio, offline media |

The shared work folder is `C:\Users\pc-server\OpenBot\Shared\filmcraft\`, with the subfolders `input`, `projects`, `scripts`, `subs`, `exports\16x9`, `exports\9x16`, and `qc`.

## Git

- The default branch is `main`, and the remote is `https://github.com/pong34811/filmcraft-skill-editer.git`.
- Commit or push only when the user asks.
