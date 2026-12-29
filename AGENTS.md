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
- **One source of truth:** FilmCraft skills live only in `Z:\github\filmcraft-skill-editer\skills`. Edit them here. The skill folders in this repo (`.claude/skills`, `.agents/skills`, `.opencode/skills`) hold only pointers: after you add, rename or remove a skill, or change its frontmatter, run `uv run --no-sync python scripts/link_skills.py` and commit the result; never edit a pointer by hand. User-level skill folders must link here with a directory junction, not hold a copy.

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
| Python runner | `uv` (`pyproject.toml` + `uv.lock`, Python `>=3.12,<3.14`): use `uv run --no-sync python <script.py>` for stdlib scripts (note: `--no-sync` does NOT install dependencies), or `--group audio` / `--group asr` / `--group align` for scripts with dependencies. When the repo lives on a network/non-local drive such as `Z:\`, set `UV_PROJECT_ENVIRONMENT` to a local SSD path on `C:` (e.g. `$env:UV_PROJECT_ENVIRONMENT = "C:\Users\pc-server\tools\venvs\filmcraft-skill-editer"`) — measured on `asr+align`: sync `55.19 s` vs `3,325.20 s` on `Z:` (~60× faster), median `import torch, faster_whisper` `19.51 s` vs `227.97 s` (~11.7× faster). |
| Thai speech-to-text | Descript MCP first; Whisper fallback (WhisperX venv `C:\Users\pc-server\tools\whisperx-venv`) only when Descript cannot be used |

Useful CLI commands:

- `filmcraft-cli commands <filter>` — list commands and their params
- `filmcraft-cli describe <id>` — show one command
- `filmcraft-cli run script.jsonl --project p.fcproj --save` — run a batch of commands
- `filmcraft-cli inspect project --project p.fcproj` — read the project back to check it
- `filmcraft-cli probe <media>` — show media info
- `filmcraft-cli export <out> --preset "<name>"` and `export --list-presets` — export a sequence

## Thai subtitles: Descript first, Whisper fallback

- Check for an existing transcript of the locked edit. Otherwise use `import_media` with a composition for local audio OR `transcribe_audio_video` for a URL, never both for one recording. Verify `wait_for_job` succeeded, then `export_transcript` as SRT. A ready server is not proof of session access; check `list_projects` before diagnosing quota or sign-in.
- **Whisper fallback (user decision 2026-12-18; GPU-first via `uv`):** if Descript cannot be used (tools missing, sign-in/quota failure, or tool calls fail after testing the `descript` server), switch immediately without waiting for the user. Prefer GPU **two-engine `faster-whisper` via `uv`** (`uv run --group asr python skills/filmcraft-thai-subtitles/scripts/transcribe_two_engine.py --dir "<subs>/subfix"`), which registers Windows CUDA DLLs via `gpu_env.py`, loads Engine A/B sequentially for 4 GB VRAM GPUs, and prints `WARNING: falling back to CPU` whenever CUDA is unavailable. Set `TH_WHISPER_CT2=C:\Users\pc-server\tools\models\whisper-th-large-v3-combined-ct2` (`biodatlab/whisper-th-large-v3-combined`, `Apache-2.0`, converted outside repo — see `filmcraft-thai-subtitles` for conversion steps; single-clip Day 56 benchmark: WER `21.58%` vs `53.68%` for `medium`). Use WhisperX CPU only as the last resort:
  `C:/Users/pc-server/tools/whisperx-venv/Scripts/whisperx.exe "<dialogue.wav>" --model large-v3 --language th --no_align --device cpu --compute_type int8 --chunk_size 6 --output_format srt --output_dir "<subs dir>"`
  (`--chunk_size 6` matters: the default 30 gives ~28 s cues.) Save the raw output under `subs/whisper_raw/`, untouched. Measured on Day 56 (60.8 s dialogue, CPU int8): ~13 min runtime, so start it early; output still needed proofreading (heard "ห้าสิบห้า" for the day number, misspelled Creeper/ปลูกข้าว, sentence-length cues that must be resegmented).
- Whisper text is a draft: proofread against the audio (names, numbers, game terms, repeated/hallucinated lines such as "ขอบคุณที่รับชม"), then resegment, align and lint like Descript output. Report which engine produced the text. Do not use FilmCraft `sequence.transcribe`.
- Save the SRT to `<footage folder>\subs\` (use `C:\Users\pc-server\OpenBot\Shared\filmcraft\subs\` only when no job footage folder is specified), split it into short one-line cues, then import it into FilmCraft with `filmcraft-thai-subtitles`.
- When you import a new SRT to replace one, delete the old caption track; do not only disable it.
- If Descript tools are missing or fail authentication, test the `descript` MCP server once; if it still fails, tell the lead (evidence + what you tried) and continue with the Whisper fallback in the same turn. Never stop the job waiting for the user.
- If the subtitle owner cannot call Descript in their session but another agent can, that agent transcribes the **locked edited dialogue** (reuse an existing Descript project for the job when one exists; do not re-transcribe) and hands the SRT to the subtitle owner. A tool that is unreachable in one agent's session must not stall the whole job between agents.

## Working rules

- **Edit in the visible FilmCraft window (user decision 2026-12-22):** while a clip is edited the user must see it happen. Open the project with `filmcraft_control.py launch --project <p>` (or MCP `open_in_filmcraft`), then edit through MCP `run_commands` with `project_path` (visible by default) or the CLI with `--bridge 127.0.0.1:9876`, and end each batch with `file.save`. Do not use headless `--project ... --save` for edits; headless is for creating the project, `inspect`, `render` and export. The window holds one project at a time, so agents take turns; if it reports unsaved changes, their owner saves first.
- Use absolute paths everywhere. Quote paths that contain spaces or Thai characters.
- Never overwrite source footage. Write a new project, export, or frame to a new path; overwrite only when the user asks.
- Back up the `.fcproj` into `<footage folder>\_backup\` before every edit batch (use `C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\backup\` only when no job footage folder is specified).
- Never treat existing MP4s as current after editing subtitles, overlay cards, or layout: re-export every modified sequence before final QC.
- **Keep ALL job assets in the footage folder (mandatory, enforced at QC):** When an editing job is given from a source footage folder (for example on `G:\My Drive\...` or any specific clip folder), store **every file related to that project**—`.fcproj` project files, `_backup\`, overlay/reference images (รูปภาพประกอบ), `.jsonl`/`.py` scripts, `subs\` (SRT + WAV), QC reports, and final `export\` (MP4) plus `subtitle\` (SRT)—inside that **same footage folder** (or its subfolders). Do NOT split files into `OpenBot\Shared\filmcraft\` or leave deliverables only in a local cache such as `D:\footage-cache\`. If you stage heavy media or run exports locally for speed or to avoid Google Drive `os error 1`, copy the saved `.fcproj` and **all** job outputs back into the footage folder before handoff. **Delivery gate:** `claude` must verify the files actually exist inside the footage folder before marking any job `delivered`. Use `C:\Users\pc-server\OpenBot\Shared\filmcraft\` only as fallback when no job footage folder is specified.
- **Project build, scripts, import and export (opencode) — where each file goes:** the footage folder is the source clip folder on Google Drive, e.g. `G:\My Drive\FilmCraft\Katy404\Minecraft\<clip title> - Katy404\`.
  - Create or reuse the single project at `<footage folder>\katy404_dayNN.fcproj`; never start a new clip in `OpenBot\Shared\filmcraft\projects\`. Check that the `.fcproj` does not already exist there before building.
  - Keep setup, import, subtitle-import and export `.jsonl` files, helper scripts and their logs under `<footage folder>\scripts\`; keep pre-edit backups under `<footage folder>\_backup\`.
  - The footage-folder `.fcproj` must reference the source video inside the footage folder (as in `saved_media_paths`), not a local `Shared\filmcraft\...\source\` copy, so the folder stays self-contained.
  - Write **both** landscape and portrait exports into `<footage folder>\export\` (one flat folder, no `16x9\` or `9x16\` subfolders): `<footage folder>\export\Katy404_DayNN_16x9_final.mp4` and `<footage folder>\export\Katy404_DayNN_9x16_final.mp4`. Write the SRTs to `<footage folder>\subtitle\` with the same stems (`Katy404_DayNN_16x9_final.srt`, `Katy404_DayNN_9x16_final.srt`); never put sidecars in `export\`. Put the handoff/README file in the footage folder root (for example `<footage folder>\katy404_dayNN_handoff.md`).
  - **QC owner:** final QC is the responsibility of the lead (`claude`).
  - When Google Drive is too slow or FilmCraft fails on a `G:` path, staging a copy under `Shared\filmcraft\` for rendering is allowed, but the saved `.fcproj`, final SRT and every output must be copied back into the footage folder and re-verified there (file list, sizes, hashes, `ffprobe`/loudness on the copied MP4s) before handoff. Handoffs quote the footage-folder paths.
  - Current layout: MP4s in `export\` (flat, both aspects, names ending `_16x9`/`_9x16`), SRTs in `subtitle\` (same stems), superseded files in `_backup\`. Use `batch_closeout_check.py --exports <job>\export --srt-dir <job>\subtitle`; it classifies by suffix and checks the same-stem SRT pairing. The old `exports\16x9` + `exports\9x16` split is legacy only.
  - **Batch export names (non-Katy404):** `export/<Timeline>_16x9.mp4`/`_9x16.mp4` + `subtitle/<same stem>.srt`; derive from the `.fcproj` sequence name, strip a leading `9x16 NN`/`16x9 NN`, remove Windows-forbidden `<>:"/\|?*`, stop on duplicates. Katy404 `Main 16x9`/`Short 9x16` keep explicit names taken from the project file (`katy404_dayNN.fcproj` → `Katy404_DayNN_<aspect>_final`); `batch_closeout_check.py` reports NAME MISMATCH/MISSING NAME.
  - Vertical caption placement: in the two-layer 9:16 layout the top and bottom panes touch (no blur, no gap); place `TH Subs` using the tested layout style (1056/864 bottom 0.4302/size 56/outline 6/lineSpacing 2.0: text bottom ~37 px above the seam, above the face, not centered; 608/1312 top 0.2814/size 46/outline 8/lineSpacing 2.0: centered on the seam); 0.683 bottom is clamped to 0.45. If it overlaps the hair/face/mouth, move the bottom pane/VTuber crop down so the face is lower; do not open a gap, add a blurred background, or stretch/squash/crop the game image, and keep cards off the seam/face.
- If any skill or wiki example still gives a `Shared\filmcraft\...` path for project, subtitle, backup or export files, treat it as the fallback only: the footage-folder rule above wins.
- Before you create a project, check whether one already exists at that path. Use the existing project and do not create a duplicate.
- Keep one main project file per job. Agents run at the same time, so do not save edits to a project that another agent is editing.
- Re-read any shared file just before you change it.
- After each change, read the result back (`inspect`, `probe`, or a rendered frame) before you report it as done.
- Do not commit secrets, `.fcproj` render caches, or media files to this repo.

### Code review after every code change

- After you write or update code (scripts `.py`/`.jsonl`/`.ps1`/`.sh`, the FilmCraft MCP server in `C:\Users\pc-server\tools\filmcraft-mcp-server`, or helper code inside a skill), run the `ponytail-review` skill on that change before you report it as done.
- Fix every real finding (wrong logic, unsafe paths/overwrites, missing checks), then run the review again until it is clean. Mention the review result in your hand-off.
- Not needed for pure text edits (SKILL.md prose, AGENTS.md, wiki pages, SRT text) or for project edits made only through FilmCraft commands.

### Completion and escalation protocol (applies to every edit job)

- **Finishing your own step is not finishing the job.** An edit request is done only when both sequences are locked, both carry the verified `TH Subs` track, both are exported with burned captions, and independent final QC passes on those exports. Reporting "my part is done, waiting for X" without actively handing off is incomplete work and is not allowed.
- **Hand off actively:** when your step is done, name the next owner and the exact input they need in the team channel (project/srt/plan path, what is already verified, what remains). Do not assume the next agent saw your files.
- **When anything is stuck, escalate at once, with evidence:** notify the lead (`claude`) in the channel and state (1) what failed, with the tool output or file evidence, (2) the impact on the job, (3) what you already tried, and (4) the recovery options and who could help investigate. Ask another member to help analyse the cause when the root cause is outside your role; do not silently stop, retry the same call, or shorten the job to fit what works.
- **The lead decides:** after escalation, `claude` picks the recovery, assigns the next owner and verifies the fix. Keep doing every independent part meanwhile; never wait for the user to re-order work that is already in progress.
- **One subtitle writer per clip:** only the owner `claude` assigns writes the `TH Subs` track and exports. If the owner's Descript fails, escalate in the same turn; `claude` decides whether to reassign or use the Whisper fallback the user approved on 2026-12-18. Do not start a second transcript in another session.
- **Status words:** say "ready for <next step>" for working files (for example uncaptioned `_review` exports) and "delivered" only after final QC. Never call a partial export the finished clip.

## Project format (one project, two sequences)

- One clip (or one multi-clip batch/date, e.g. 10 clips = 20 sequences) = **one `.fcproj` only**, holding a pair of sequences per clip:
  - `Main 16x9` — 1920×1080, 60 fps, preset "YouTube 1080p Full HD"
  - `Short 9x16` — 1080×1920, 60 fps, preset "YouTube Shorts 1080×1920"
- Do not create separate landscape and portrait projects. Do not make 1:1 square sequences.
- Treat an edit request as end-to-end unless explicitly scoped otherwise: lock `Main 16x9`, match `Short 9x16` in the same project, caption both and export both with burned captions and matching SRTs. No repeat order is needed.
- Keep the job open until both sequences have exactly one verified `TH Subs` track each and independent QC passes on the latest exports (frames, visible Thai, sync, audio, media online). A partial export is not delivery.
- Immediately escalate blockers to the lead with evidence, impact, attempted fixes and options. Involve a specialist for root-cause analysis as needed. The lead decides the permitted recovery, assigns the next owner and verifies the fix; continue independent work without waiting for the user to restart the job.
- Thai subtitles in both sequences: font Mitr Bold, size **56**, one line per cue, ≤14 Thai characters (rules in `filmcraft-thai-subtitles`).

## Team roles (channel filmcraft-edite, updated 2026-12-06)

| Agent | Role |
|---|---|
| claude | lead: brief, assign work, final QC before delivery (aspect ratio, frames, subtitles, −14 LUFS, offline media) |
| hermes | landscape edit: sequence `Main 16x9` and overlay reference cards (mirrored to `Short 9x16` timings) |
| Antigavity | portrait edit: sequence `Short 9x16` |
| chatgpt | Thai subtitles and titles (Descript first, Whisper fallback → SRT → resegment → import into both sequences; one writer at a time) |
| opencode | build the project, `.jsonl` scripts, import footage, export MP4 of both sequences |

- Edit only your own sequence. Back up the project before you change it.
- Do not save headlessly over a project that is open in the FilmCraft app.
- After the final edit or subtitle change and final MP4 export, `claude` (or an independent reviewer) must run final QC on the delivered MP4s—exporter self-checks do not count as final QC.

## Day 56 status and delivery gate (2026-12-18)

This record predates the `export/` + `subtitle/` migration; its paths are historical.

- `katy404_day56.fcproj` is the only project for the clip. `Main 16x9` and `Short 9x16` are each 3,649 frames (60.817 s, 60 fps). After subtitles the project is 171,637 bytes, with one `TH Subs` track per sequence (70 cues each); the pre-subtitle backup is `projects/backup/katy404_day56_before_export9_20261217_213037.fcproj`.
- Descript project `Katy404 Day56 - Thai subtitles edited dialogue` (`ea0b4dff-839f-4955-b297-921b06daffaa`) holds the transcript of the locked 60.8167 s dialogue. Reuse it; do not transcribe again. The final SRT is `exports/Katy404_Day56_16x9_sub_review.srt` (70 cues), also copied beside the vertical export.
- Subtitle work and exports are complete: `exports/Katy404_Day56_16x9_sub_review.mp4` and `Katy404_Day56_9x16_sub_review.mp4`, 1920×1080 / 1080×1920, 60 fps, 3,649 frames, 60.8167 s, about 20 Mbps, −14.1 LUFS, no black frames. The files are `_review` because final QC has not run yet; do not rename them `_final` before lead QC.
- Timing: keep opencode's forced-alignment times. My first gap audit wrongly moved cue 7 to 32.09 s; Descript had padding there and alignment puts "ขอบคุณคนดูที่" at 33.417 s. Do not re-time cue 7.
- Delivery still waits on `claude` final QC (frames, visible Thai, sync, audio, media). If anything is stuck, notify the lead with evidence; the lead decides the recovery. A `_review` export without QC is not delivery.

Fallback / temporary staging folder (use **only** when no source footage folder is specified, or while staging heavy media locally before copying all outputs back): `C:\Users\pc-server\OpenBot\Shared\filmcraft\`, with subfolders `input`, `projects`, `scripts`, `subs`, `export`, `subtitle`, and `qc`.

## Git

- The default branch is `main`, and the remote is `https://github.com/pong34811/filmcraft-skill-editer.git`.
- Edit this repo only on `main`; do not create branches or open PRs.
- Write commit details, release notes, and summary reports as bullet points.
- Commit or push only when the user asks.
- Commit only the files you changed, staged by name. Never use `git add -A`, `git add .`, `git add -u` or `git commit -a`: while an agent runs, Multica temporarily adds its internal instructions to this file, and this repo is public.
- To change `AGENTS.md` itself, stage only your own lines with `git add -p AGENTS.md`. Check `git diff --cached` before you commit and `git diff origin/main HEAD` before you push: Multica's instructions must not appear in either.

## LLM Wiki

โฟลเดอร์ `wiki/` คือฐานความรู้ถาวรที่ช่วยให้ agent เข้าใจการทำงานและ skill ใน repo ได้เร็วขึ้น

- `wiki/README.md` — คำอธิบายระบบ wiki
- `wiki/index.md` — ดัชนี skill ทั้งหมดและสถานะ
- เมื่อเพิ่ม skill ใหม่ ให้อัปเดต `wiki/index.md` และ (เสนอ) สร้างหน้าย่อยใน `wiki/skills/`

## Third-party skills and wiki maintenance

- Before adding or updating an external skill or plugin, read its upstream README and record its repository, install method, scope, version or commit, check date, compatibility, breaking changes, hooks, and always-on context in `docs/third-party-skills.md`. Keep credentials out of repo files and use environment variables for API keys.
- Review always-on instructions and hooks before enabling or upgrading them. Do not force-update or delete user-level skill copies outside this repo unless the task explicitly authorizes that change; record stale copies and let their owner decide.
- Third-party skills ship with this repo: files in `skills/ffmpeg-skill/` and `third_party/` (sources, licenses and update steps in each `VENDORED.md`), plugins and MCP servers in `.claude/settings.json` and `.mcp.json` (Claude Code), `.codex/config.toml` and `.agents/plugins/marketplace.json` (Codex), `opencode.json` (OpenCode), and `.agents/skills.json` plus `.agents/plugins/filmcraft-mcp/mcp_config.json` (Antigravity CLI). Pin every version and change it in all of these files together; `tests/test_agent_configs.py` compares them. Hermes has no config file in this repo: it reads `.agents/skills/` after `hermes skills trust`, and its pinned MCP, `superpowers` and `ponytail` versions are in the Hermes steps of `README.md` and `docs/third-party-skills.md`, which no test compares, so update those by hand. `third_party/astral/` and `third_party/caveman/` are linked only in `.opencode/skills/` and `.agents/skills.json` so Claude Code and Codex do not see duplicates with their plugins. Check the license before copying files: this repo is public, so leave out anything that may not be redistributed, and ask the owner when it is unclear.
- Use Hyperframes for graphics or images that will be brought into FilmCraft. FilmCraft remains the primary editor and export pipeline.
- Treat the generic Whisper skill as reference material. For Thai subtitles, follow `filmcraft-thai-subtitles`: Descript first, local two-engine faster-whisper through `uv` when Descript is unavailable, then proofread, resegment, align, and lint. Never use FilmCraft `sequence.transcribe`.
- Keep `wiki/README.md` and `wiki/index.md` aligned with the current project skills and their frontmatter, and link to the dated third-party compatibility report without counting third-party skills as project skills. Run `scripts/check_versions.py` after wiki or version-list changes.