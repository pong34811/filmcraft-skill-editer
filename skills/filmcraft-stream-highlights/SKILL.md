---
name: filmcraft-stream-highlights
description: Use when clipping stream VOD highlights into FilmCraft.
version: 0.3.4
author: Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [FilmCraft, Livestream, Highlights, Thai, VTuber]
    related_skills: [filmcraft-project-export, filmcraft-project, filmcraft-thai-subtitles, filmcraft-workflow-edit]
---

# Stream VOD Highlights -> FilmCraft Timelines

Turns a folder of multi-hour livestream VODs into an inventory, a list of 30 s – 3 min short-clip moments (gameplay / fun / meme / talk), and one FilmCraft sequence per moment inside a single job `.fcproj`. It does not add subtitles, cards, zooms, BGM, or exports — those are later passes (`filmcraft-thai-subtitles`, `filmcraft-workflow-edit`, `filmcraft-project-export`). Analysis reuses the tested funnel in `D:\agent-seacrh-virus-cut\work` (numpy, faster-whisper, Pillow); the FilmCraft step is `scripts/fc_highlight_timelines.py` (stdlib only).

User-facing text — inventory, clip table, report, chat — is Thai; keep code, paths, ids, category keys and timestamps literal.

## When to Use
- "ตรวจสอบและจัดทำรายการฟุตเทจทั้งหมดในโฟลเดอร์นี้" + "หาช่วงน่าสนใจทำคลิปสั้น".
- "ช่วงเล่นเกม / ช่วงสนุกสนาน / ช่วง meme", length "30 วิ – 3 นาที".
- "วิเคราะห์ footage เสร็จแล้วสร้าง Timeline แต่ละคลิปใน FilmCraft".
- Any channel (Hoshi_1489, Katy404, …); the folder changes every job.
- Not for a single recording whose `Main` sequence is already edited (zooms, SFX, approved subs) and the user asks for a highlight timeline of it: skip this funnel and follow `filmcraft-project-export` → `references/highlight-from-edited-sequence.md`, which reuses the approved layers and the reviewed SRT.

## Prerequisites
- FilmCraft CLI `C:\Program Files\FilmCraft\filmcraft-cli.exe` (v0.21.0, not on PATH).
- Highlight repo `D:\agent-seacrh-virus-cut` with venv `work\.venv` (`numpy faster-whisper pillow pytest`, plus `nvidia-cublas-cu12 nvidia-cudnn-cu12` on NVIDIA). Load its skill by reading `D:\agent-seacrh-virus-cut\.agents\skills\long-video-highlight-clipping\SKILL.md` with `read_file`: it holds the funnel details (batched Whisper, CUDA DLL fix, hallucination cleanup, reviewer schema).
- ffmpeg/ffprobe (the repo's `config.py` resolves them).
- Local disk space ≈ total size of the sources if they sit on `G:\My Drive` (see Pitfalls).

## How to Run
Invoke every stage through the `terminal` tool with `HIGHLIGHT_JOB` exported; long stages (`features`, `transcribe`) run as `terminal(background=true, notify=true)`. Delegate the per-video judgement pass with `delegate_task` (one child per VOD). Build sequences with the script below, then read the project back.

## Quick Reference
- `export HIGHLIGHT_JOB='D:/agent-seacrh-virus-cut/work/<channel>/<job>/job.json'`
- `work/.venv/Scripts/python.exe pipeline.py inventory|features|shortlist|transcribe|sheets|packets|briefs` (cwd `D:/agent-seacrh-virus-cut/work`)
- `work/.venv/Scripts/python.exe tools/gpu_smoke.py` (before `transcribe`)
- `python snap.py <source_id> <seconds>...` (snap cuts to silence)
- `uv run --no-sync python scripts/fc_highlight_timelines.py import|sequences|verify ...`
- `filmcraft-cli run <x>.jsonl --save-as <new>.fcproj --compact` (new) / `--project <p>.fcproj --save --compact` (existing)
- `filmcraft-cli inspect project --project <p>.fcproj --compact > insp.json`
- `filmcraft-cli probe <media> --compact` · `filmcraft-cli render --seconds S --out f.png --scale 0.25 --project <p>`

## Procedure
0. **YouTube live source.** When the user gives a YouTube live/VOD URL instead of a folder, download it first with `youtube-downloader` (staging on `D:`, verified copy into `G:/My Drive/FilmCraft/<Channel>/<YYYY-MM>`), then use that folder below.
1. **Inventory read-only.** List the footage folder with `search_files` (target=files, `*.mp4|*.mkv|*.mov`), then ffprobe each file (codec, w×h, fps, duration, size) from Python with list args — names contain Thai, `【】`, `｜`, `⧸`. Report the table to the user in Thai.
2. **Ask once** (single `clarify`), skipping anything already stated — this user's standard brief ("30 วิ – 2.50/3 นาที", ช่วงเล่นเกม/สนุกสนาน/meme/พูดคุย, "สร้าง Timeline แต่ละคลิปได้เลย") already answers everything, so ask nothing and run straight through to built timelines: clips per VOD (default 4–8), approval checkpoint before building (default ask), sequence aspect, timeline name format (default `{title}-{game}-vdo`). Check the channel/team memory for a standing layout before defaulting: this user's shorts are 9:16 two-pane (game top, VTuber full-width bottom, no blur) per `filmcraft-square` Mode B, while `16:9` is the Main/assembly pass — a bare "short clip" request is not automatically 16:9.
3. **Game/topic profiles first.** Read `references/topics/README.md` and the profile of every game in the folder (see the table in that README) and `references/retention-youtube.md` (will viewers watch to the end: hook in 1–3 s, cut silence > 8 s, end right after the reaction): layout, what makes a good clip, known traps, and what the user kept or deleted last time. Paste the relevant profile into each reviewer brief. A game with no profile gets a new file from the closest one. After the job, append the kept/deleted clips and new traps to each profile.
4. **Job file.** Create `D:/agent-seacrh-virus-cut/work/<channel>/<job>/job.json` (copy keys from an earlier job, e.g. `work/hoshi_1489/2026-09/job.json`): `INPUT_DIR` = footage folder, `CLIP_MIN_S` 30, `CLIP_MAX_S` 180, `CATEGORIES` `["gameplay","fun","meme","talk"]` (`talk` = ช่วงพูดคุย; the reviewer template only defines the first three, so define `talk` in the per-video brief hint), `CLIPS_PER_VIDEO`, `LANGUAGE` `th`, `APPROVAL`, `TRANSCRIBE_PAD_S`, `GAME_OVERRIDES` for EVERY file (file-name substring → Timeline game name, from the topic profiles) — without it reviewers invent generic names (e.g. `survival-coop`, `LIVE`) that end up in timeline names. Heavy analysis artifacts (wav, frames, transcripts) stay in this work dir, never on the Drive footage folder.
5. **Funnel** (cheapest first): `inventory` → `features` (one 16 kHz wav per VOD, 60 s windows / 30 s hop) → `shortlist` → GPU smoke → `transcribe` (shortlist spans only) → `sheets` → `packets` → `briefs`. Print shortlist coverage minutes before `transcribe`.
   - **Extra signals (StreamLadder ClipGPT style, `references/streamladder-clipgpt.md`):** for a YouTube live with chat replay, fetch `live_chat` with yt-dlp and add 30 s windows above the VOD's 90th percentile of chat/laugh-token rate (shifted 20 s earlier) to the shortlist; after `transcribe`, add every "clip that" phrase hit (`คลิปไว้`, `ตัดตรงนี้`, `clip that`, …) as a must-review span. Count chat messages per VOD before using them: small channels often have only 0–20 replay messages per live, which is no signal; say so in the report and rely on audio + transcript + sheets.
6. **Judge** with `delegate_task`, one child per VOD (≤8 per call), context = the rendered `review/brief_vNN.md`; each writes `review/vNN.json` (`id, source_id, start_s, end_s, category, title_th, reason`, optional `game`) plus `virality` 0–100 = `energy` + `action` + `reaction` + `standalone` (0–25 each, keep the parts). `standalone` ≤ 10 means the clip needs earlier context: move the start back or drop it. Categories come from transcript + contact sheet, not the file title. Run `work/.venv/Scripts/python.exe -m pytest work/tests` as the gate; then snap ends with `snap.py`.
7. **Approve.** `python build_timelines.py` merges reviews into `candidates.json`. Show the user a Thai table sorted by `virality` high → low (clip, score, category, start–end, length, title, low-confidence flag; clips under 40 go to a separate สำรอง list) and wait if `APPROVAL` is ask. When the user already ordered "build each clip" (`APPROVAL` auto), build every clip including the under-40 ones and list those ids as safe to delete.
8. **Project.** Look for an existing `*.fcproj` in the footage folder and the local cache folder (step 9) and reuse it; otherwise the job project is `<footage>/<channel>-<job>-highlights.fcproj`. **Keep the project in the ordered footage folder (`<footage>/`)**: even if you build/open from the local cache (`D:/footage-cache/<channel>/<job>/`) because FilmCraft hits `os error 1` on huge Drive VODs, always copy the saved `.fcproj` back into `<footage>/` at the end of every build/edit pass so the project and source footage always live together in the folder the user ordered. Back up an existing one to `<footage>/_backup/<name>_before_highlights_<HHMMSS>.fcproj`. If the FilmCraft app has it open, add sequences only through `--bridge 127.0.0.1:9876` and finish with `file.save` (see `filmcraft-project-export`). A headless `--save` or reopen while the user is reviewing in the app overwrites their unsaved deletions and trims: deleted timelines come back and clip lengths revert. Check `inspect project --bridge` for `dirty:true` first. If it is dirty, ask the user to save, or merge through the bridge. When no FilmCraft process is running, build headlessly, then start `filmcraft.exe --control 9876` and `file.open` the project through `--bridge` (expect `missingMedia: 0`) so the user can review the timelines live.
9. **Probe gate.** `filmcraft-cli probe` one source. If it fails with `Incorrect function. (os error 1)`, copy the VODs to a local folder `D:/footage-cache/<channel>/<job>/` with identical names and pass `--media-dir`. Start the copy early (in parallel with analysis) as a background job; from git-bash wrap it in PowerShell, because `cmd //c robocopy "G:\..."` mangles the quoted paths and exits 0 having copied nothing: `powershell -NoProfile -Command "robocopy '<drive folder>' 'D:\footage-cache\<channel>\<job>' *.mp4 /J /NP /R:2 /W:5 /LOG:'<...>_copy.log'; exit \$LASTEXITCODE"` — robocopy exit 1 means files copied OK (only ≥8 is failure); read the log's Files/Bytes summary, then re-probe one local file. Before creating a project, also list the cache folder: a teammate may already have a `*-highlights.fcproj` there, and step 8's reuse/backup rule applies to it.
10. **Build** (cwd = footage folder, skill dir = `$S`):
   ```
   uv run --no-sync python "$S/scripts/fc_highlight_timelines.py" import --inventory <work>/inventory.json --candidates <work>/candidates.json --out highlights_import.jsonl [--media-dir <local>] [--inspect insp.json]
   filmcraft-cli run highlights_import.jsonl --save-as "<p>.fcproj" --compact
   filmcraft-cli inspect project --project "<p>.fcproj" --compact > insp.json
   uv run --no-sync python "$S/scripts/fc_highlight_timelines.py" sequences --inventory ... --candidates ... --inspect insp.json --out highlights_sequences.jsonl
   filmcraft-cli run highlights_sequences.jsonl --project "<p>.fcproj" --save --compact
   ```
   Each clip = `file.newSequence` (1920×1080, 60 fps, 4V/4A) + `timeline.place` (`track:"V1"`, `seconds:0`, `sourceIn:{seconds}`, `duration:{seconds}`) — linked audio comes along. Re-runs skip sequences whose name already exists. Use `--width 1080 --height 1920` only for an ordered 9:16 pass.
11. Copy `<channel>-<job>-highlights.fcproj`, `candidates.json`, and a Thai `highlights_report.md` (inventory table + clip table + low-confidence list) into the ordered `<footage>/` folder (even when built in `D:/footage-cache/`) and verify all three files exist in `<footage>/` before reporting done.

## Pitfalls
- FilmCraft could not open the 4–7 GB VODs on the Google Drive mount (`Incorrect function. (os error 1)`) while ffprobe, Python, and a 7 MB file on the same mount worked; Thai/`｜`/`⧸` names are fine locally. Import local copies.
- `run` without `--project` plus `--save` errors on a missing file; a new project needs `--save-as`, which silently overwrites — check the path first.
- Media/sequence ids come from the project; never hardcode them. The script maps media by file name from `inspect project`.
- testsrc clips encoded yuv444 show as "unreadable" offline media in FilmCraft; use `-pix_fmt yuv420p` for synthetic test media.
- The faster-whisper highlight transcript is selection evidence only. For captions use Descript first, or the Whisper fallback per `filmcraft-thai-subtitles`; proofread against the actual audio.
- Batched Whisper segments are ~30 s and coarse: cut points are approximate; list low-confidence clips in the report instead of calling them verified.
- Stream titles lie about content (a "FREE TALK" can contain a game); set `GAME_OVERRIDES` or per-candidate `game` from what the review saw.
- Never write analysis wavs/frames into the Drive folder: it syncs GBs for nothing.
- Verify every audio wav is full length before scoring: `extract_wav` trusts mtime, so a wav left by a killed run is newer than the source but truncated; compare its duration to `inventory.json` (tolerance 1.5 s) and delete mismatches before re-running `features` — a short wav silently shortens the shortlist.
- Job values must reach reused helpers: `transcribe.run()` bakes its own pad default, so `pipeline.py` calling `run(sid)` ignores `TRANSCRIBE_PAD_S`. Read the job value into a module constant or `functools.partial` the call; changing a module constant after import does not change a default bound at def time.
- A tool timeout on a resumable stage is not failure: `sheets` skips existing frames and `transcribe` resumes from its `.partial` file — re-run, then check counts.
- Review only the final `transcripts/<id>.json`, never `.partial.json`: the partial is rewritten per span and is not a complete transcript.
- Confirm each local media copy's size and ffprobe duration match `inventory.json` before FilmCraft import; a truncated copy imports but renders as offline placeholders.
- Pass native Windows tools (`.venv/Scripts/python.exe`, ffprobe/ffmpeg, `filmcraft-cli`) drive-letter paths (`D:/...`) from Git Bash, not `/d/...`: a leading slash is rewritten to a backslash-relative path (`\d\...`) for native .exe files, so the call fails with 'No such file or directory'. This applies to every path argument, not only `HIGHLIGHT_JOB`.
- The reviewer output schema has no `game` field, but timeline names need one: add `game` to every clip before building, or names fall back to `<title>-vdo`. Take it from what the review saw, not the filename.
- `pipeline.py briefs` (the last stage of a chained run) rewrites every `review/vNN.brief.md` with an empty hint, so per-video hints (game, extra `talk` category, virality fields) vanish. Render hinted briefs with a job-local script after the chain ends, or start reviewers per video as soon as its transcript lands and re-render afterwards (Aommimama 2026-11: `make_briefs.py`).
- Run `sheets` in its own background process right after `shortlist` (it needs no transcripts), then render the brief + packet for each video and dispatch its reviewer as soon as `transcripts/vNN.json` lands, instead of waiting for the whole chain: reviewers take ~5 min each, while transcription of a 40 h folder takes hours.
- `build_timelines.py` is the Resolve path (it reads `resolve_clips.json`); for FilmCraft merge `review/v??.json` into `candidates.json` directly and build with `fc_highlight_timelines.py sequences`/`import`.
- Never leave `.fcproj` only in `D:/footage-cache/...`: the user looks in the ordered footage folder (`G:\My Drive\...`). Always copy `.fcproj`, `candidates.json`, and `highlights_report.md` back to `<footage>/` and verify they are present there before reporting done.

## Verification
`uv run --no-sync python "$S/scripts/fc_highlight_timelines.py" verify --candidates <work>/candidates.json --inspect insp.json` after a fresh `inspect project` → `N/N sequences OK` and exit 0 (every candidate has a sequence whose duration equals `end_s-start_s` ±0.05 s). Then render one frame per a few sequences with `filmcraft-cli render --seconds 1`; if `vision_analyze` has no credits/quota, do not claim visual verification — check the PNG is not a placeholder (full-range color, non-trivial stddev) and state that frames were not visually checked.
