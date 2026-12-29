---
name: filmcraft-project-export
description: Use when building/editing/exporting FilmCraft batch jobs.
version: 0.8.2
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [FilmCraft, Video, Batch, Export, Thai-Subtitles]
    related_skills: [video-cut-review, subtitle-audio-sync]
---

# FilmCraft Multi-Timeline Projects & Export

Build one `.fcproj` per job with a `16:9` timeline per source clip, adding a `9:16` timeline only when requested, then verify and export the requested sequences with the matching YouTube preset. Use this for `filmcraft-cli` work (v0.21.x): edits go through the open app so the user can watch; exports run in the open app or headless on the saved file. Headless edits are only for setup before review or when the app is closed. The CLI is not on PATH, so call the exe by full path. See `scripts/filmcraft_export_all.py` for the manifest-driven open-then-export loop.

## When to use
- A batch of source clips must become a project with both landscape and vertical timelines.
- You need to add timelines to an existing `.fcproj` (e.g. vertical versions for clips already edited in landscape).
- You need to remove timelines from an existing `.fcproj` (e.g. drop unused `9x16` versions after the 16:9 edits are finished).
- You need to export multiple sequences to 1080p 16:9 and 1080×1920 MP4.
- You need a highlight/recap timeline cut from an already-polished Main sequence in the same project: follow `references/highlight-from-edited-sequence.md` (rebuild by re-placing source windows and carrying zooms, SFX gains, voice stem and caption style over; do not duplicate-and-ripple Main).

For one JSON result per command, use [the installed fc CLI](references/fc.md) for ASR, alignment, export, QC or copy.
Run `uv run --no-sync fc --help` from the repository root. Use `--job` before the stage to record timing.

## Measure pipeline stages

For timed runs, use the [stage wrapper](references/timing-quickstart.md) and verify exit codes and outputs.
Exclude failed, skipped and dry runs. See [baseline commands](references/timing.md) for repeat measurements.

## Always-on rules
- **Route by the user's requested outcome:** when they name a local source and ask for an edit in FilmCraft, follow the supplied full-edit brief/cut list in an editable sequence. Do not run highlight discovery or substitute a short highlight/sample for the requested edit unless they explicitly ask for highlights or a sample. Treat an already-approved preview as a style reference, not the final deliverable. If the brief does not define the edit and full-edit versus highlight scope is genuinely unclear, ask one focused question before choosing.
- One job = one `.fcproj` unless the user asks for separate projects, stored in the job's footage folder. Each clip gets a `16:9` (1920×1080, 60 fps) sequence named `<Timeline name>`. Add a `9:16` sequence named `9x16 NN <Timeline name>` only when the brief asks for vertical — a brief that says "preset แนวนอน" for video and subtitles means landscape only.
- A "ตัดต่อตั้งแต่ต้นจนจบ" brief means the full edit pass: Thai subs, illustration images found online, SFX from the user's library, BGM, and a mix where the clip's own voice stays clearly louder than BGM and SFX. Follow `references/full-edit-pass.md`.
- **Choose the requested edit mode before planning cuts.** For real-time/no-jump-cut footage, keep the specified recording/gacha sections continuous at 1×; do not cut internal pauses or speed up pulls. Trim only ranges the user explicitly approved. If the continuity scope is unclear, ask one focused question. When removing an aspect ratio, verify the delivered `.fcproj` contains only requested ratios; label any preserved old project as a rollback copy rather than implying its timelines were deleted.
- Edit in the open FilmCraft app so the user can watch, not headlessly in the background. Start the app with `--control 9876`, `file.open` the project through `--bridge 127.0.0.1:9876`, send every edit script through the bridge, and end each script with `file.save`. Headless `--project … --save` is only for setup before the user is watching, `inspect`/`render`/`export` of a saved file, or when the app is closed. Setup and pitfalls: `references/live-app-bridge.md`.
- **A re-edit in a new mode keeps every layer the user already approved.** When switching jump-cut → real-time (or rebuilding a project), carry over the approved zoom beats, subtitle style and card positions. Map old beats to source time through the old V1 segments (`source_in + (t − start)`), then place them at `src − V1 sourceIn` on the new timeline. Dropping an approved layer looks like a regression even when the new ask was met.
- QC a teammate's "done" against each numbered user ask with measurements, not their summary: real-time = one V1 item at 1×; voice louder = stem-dominance gap vs source (`references/full-edit-pass.md` §4); SFX = files from the user's library, one clip per hit; plus the approved style layers. If an export of a failing version is still running, `jobs.cancel` it, take the write turn, fix it live and re-export rather than waiting ~50 min for a file that will be rejected.
- "square แนวนอน แต่ละคลิป" means one 16:9 timeline per clip in the single job `.fcproj`.
- Never overwrite source `.mov`/`.mp4`; write new project/export paths.
- Back up the `.fcproj` before a bulk add, edit, or deletion (`_backup/<name>_before_<action>_<HHMMSS>.fcproj` in the job folder; use `_work/backup/` if that is the job's convention).
- One writer per `.fcproj`. Before a write, confirm in the shared channel that no one else holds the project lock and announce the write turn. Check the live app's `dirty` and `revision` via `inspect project --bridge`; a stale `.fcproj.lock` file is not proof the app is idle. If another editor is active, do not create or run mutation scripts; finish read-only analysis and give the findings to the current writer. A save replaces the whole file and can discard the other editor's unsaved changes. Before executing any plan generated from a snapshot, re-check the project's current sequence contents; live saves can change clip IDs and timings.
- The `export` subcommand uses the *active* sequence: open the target immediately before it. `file.exportMedia` takes `"sequence": <item id>` and exports that sequence directly, so a two-line `run` JSONL (16:9 id, then 9:16 id, each with `burnCaptions`, `captionSidecar:"srt"`, `wait:true`, plus `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}`) exports both without `sequence.open`. Get the ids from `inspect project` (`"type":"Sequence"` entries, field `item`). `inspect sequence` with no id reports the active sequence, not a named one.
- For subtitle-synced image refreshes, use the current SRT and current project readback; never execute a placement plan or JSONL generated from an older snapshot. Reuse imported cards unless the review identifies a missing or unsuitable asset.
- Keep `export/` to what the brief actually asks for: when a superseded version is still present, move it to `_backup/<action>/` instead of deleting it, and delete permanently only when the user explicitly asks. Re-export under the same filename so existing links stay valid, with the original copied to `_backup/` first.

## Task guides

- [Retiming cards](references/card-retiming.md) — open before syncing Video 2 cards to verified cues. Never assume the old order.

- [Splitting and importing Thai cues](references/subtitle-import.md) — open before creating TH Subs for either aspect.
  Try Descript first, then Whisper if unavailable. Check drafts against audio and replace old tracks instead of disabling them.

- [Removing caption tracks](references/subtitle-removal.md) — open for subtitle removal only. Keep timelines and standalone SRTs.

## 9:16 caption placement: on the seam (two layers touching)

Use this for the standard two-pane `Short 9x16` (game top y 0–1056, VTuber bottom y 1056–1920) and any 9:16 layout with a visible face. The two layers touch: no blurred fill and no gap between them. The seam is their shared boundary; the caption block is placed on that seam, above the face.

1. Verify the layers touch: the bottom edge of the top pane equals the top edge of the bottom pane; no blurred fill and no gap. The seam is the shared boundary (standard 1056/864; full-slide 608/1312).
2. Place the block on the seam: horizontally x=540 in the 1080-wide frame; vertically use the layout's seam position (1056/864 bottom 0.4302/size 56/outline 6/lineSpacing 2.0 (text bottom ~37 px above the seam, above the face, not centered); 608/1312 top 0.2814/size 46/outline 8/lineSpacing 2.0 (centered on the seam); 0.683 bottom is clamped to 0.45). The block sits above the face; use the same x/y for the whole clip. Do not cover the hair, face, or mouth; keep it out of the Shorts UI zone at the bottom (~bottom 20%).
3. If the block overlaps the hair/face/mouth, lower the bottom pane/VTuber crop so the face moves down; keep the block on the seam. Do not open a gap, add a blurred background, stretch/squash, or crop the game image to make room.
4. Cards/other V2 overlays near the seam/face: move or shrink them so they do not touch the caption block. A card may sit above the seam, not over the text.
5. Verify with frames at the first, middle, and last caption-bearing cue and at a card: block on the seam, face clear (or lower by crop), no bottom-UI overlap, same position across the clip. Check both aspects when the 16:9 twin has a different safe area.

## Timeline cleanup

Before [deleting requested timelines](references/timeline-cleanup.md), verify the backup and live target IDs.
Preserve source media and kept sequences. Restore on unexpected changes, never retry a partial deletion blindly.

## Batch close-out and Thai summary

Use after the last edit of a multi-clip batch, or when asked "สรุปงานตัดต่อ <ช่อง> (<วันที่>)". The target state and the open-item checklist are in `references/batch-closeout-standard.md`.

1. Read back the live project: `inspect project --bridge 127.0.0.1:9876` → 2×N sequences, `dirty:false`. Per sequence, `sequence.open` then `captions.list` → exactly one `TH Subs` track, Mitr Bold; size 56 for 16:9/1056/864 and 46 for 608/1312; margin 0.1706 and lineSpacing 2.0 for 16:9 and the tested 9:16 style (1056/864 bottom 0.4302/size 56/outline 6/lineSpacing 2.0; 608/1312 top 0.2814/size 46/outline 8/lineSpacing 2.0) for 9:16; 0.683 bottom is clamped to 0.45, the same cue count in both aspects of a clip.
2. Count V2 cards per timeline in both aspects. A 9:16 timeline carries the same cards at the same times as its 16:9 twin. Flag a clip that uses the same image twice.
3. Run the read-only check through the `terminal` tool:
   `uv run --no-sync python scripts/batch_closeout_check.py --project "<job>/<name>.fcproj" --clips <N> --exports "<job>/export" --srt-dir "<job>/subtitle" --watch "<unconfirmed names>"`
   It lists MP4s older than the project save (STALE), missing exports, files without a _16x9/_9x16 suffix, missing same-stem SRTs in subtitle/ (or an SRT left in export/), NAME MISMATCH/MISSING NAME against the Timeline-derived stems (Katy404 Main 16x9/Short 9x16 excepted), cues < 0.5 s, cues that start with "ๆ", and watch-word hits. Exit 0 = nothing open.
4. Re-export every STALE or missing MP4 (Steps 7–9 below; the headless script skips and clears STALE on sequences it can prove unchanged), then have someone other than the exporter run final QC on the new files.
5. Check uncommitted skill work with `git -C <skill repo> status --short skills/`. Commit only when the user asks.
6. Write the summary in Thai from `templates/batch-summary-th.md`. List every open item with its clip number; never call a flagged cue or name "confirmed".


### Filename rules (batch export)

- MP4: `export/<Timeline>_16x9.mp4` / `export/<Timeline>_9x16.mp4`; SRT: `subtitle/<same stem>.srt`.
- Strip only a leading `9x16 NN ` or `16x9 NN `; remove Windows-forbidden `<>:"/\|?*` and control characters; do not rename a base that legitimately starts with those words.
- If two Timelines normalize to the same stem, stop and report; never overwrite.
- Katy404 exception: sequences named `Main 16x9` / `Short 9x16` keep their existing explicit manifest output (`--explicit-outputs` in the old scripts); do not apply the new name to them.
- `batch_closeout_check.py` also flags `CUT OFF` (missing tail), `WRONG SHAPE` (aspects swapped), `WRONG LENGTH` (over 0.1 s off the sequence, counted like FilmCraft: last item on any track, even disabled, or the in/out range) and `EMPTY SRT`.
- `batch_closeout_check.py` flags `NAME MISMATCH`/`MISSING NAME`; `Main 16x9`/`Short 9x16` must be exported as `<project file name without _vN>_<aspect>_final`; run it on the real folder after renaming.

## Steps
1. Probe each source (`filmcraft-cli probe <file>` or ffprobe). Confirm 1920×1080, 60 fps, AAC; record the exact filename and duration.
2. Check for an existing `.fcproj` in the job folder. Reuse it; never create a duplicate. If creating, choose the final name now — `--save-as` silently overwrites.
3. Back up the project before the first bulk change.
4. Write a `.jsonl` setup: `file.newBin` name=Footage (id 1), then `file.import` with `paths` and `bin: 1`; per clip, `file.newSequence` (name, width, height, fps, video:4, audio:4) followed by `timeline.place` (`item` = media item id, `track:"V1"`, `seconds:0`, `insert:false`). Media item ids start at 2 after the Footage bin; capture the ids and new sequence ids from each `ok` line.
5. Run: `filmcraft-cli run <setup>.jsonl --project <new>.fcproj --save --compact` for a new project, or `--project <existing>.fcproj --save --compact` to add timelines. Check every line shows `ok:true`; a failed line stops the batch unless `--keep-going`.
6. Verify with `inspect project --compact`: the Footage bin must list every source as `Movie`, and the root must contain exactly 2×N `Sequence` items. Open one 16:9 and one 9:16 sequence and check 1920×1080/1080×1920 at 60 fps, duration equal to the source, and the clip on V1/A1 at 0.
7. Export with a manifest. `uv run --no-sync python scripts/filmcraft_export_all.py --project <p> --manifest <m>` checks for a non-empty `TH Subs` track, then exports each listed sequence with `"sequence"` and `"range":"entire"` in `file.exportMedia` (export itself switches and saves nothing; when the controlled window is open, the caption preflight opens each listed sequence without saving and restores the original active sequence). When the controlled app already shows the project it exports from that window, so unsaved edits are included and the file is not written behind the app; otherwise it runs headless on the saved file. Headless runs skip sequences unchanged since their last scripted export; `--jobs N` exports several at once and `--force` exports all ([rules and limits](references/export-jobs.md)). It stops with exit 1 on a failed export, an `ok:false` line, offline media, or a missing/empty output file. **If the project is open in the live app** (the usual case for "render คลิปทั้งหมด"), do not touch the file headlessly: right before exporting, read the sequence list from `inspect project --bridge 127.0.0.1:9876` (the user deletes/trims timelines in the app between turns, so the earlier count and durations are stale), write one `file.exportMedia` line per sequence (`sequence:<item>`, `range:"entire"`, preset, `wait:true`, `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}`, output absolute `<project folder>/export/<Timeline>_16x9.mp4` / `<project folder>/export/<Timeline>_9x16.mp4` derived from the sequence name (strip a leading `9x16 NN `/`16x9 NN `, remove Windows-forbidden characters, stop on duplicates; `filmcraft_export_all.py` does this from the manifest), with `\/:*?"<>|` replaced) and run it with `run <x>.jsonl --bridge 127.0.0.1:9876 --keep-going` as a background job; write the SRT sidecars to `subtitle/` with the same stems, and the `{n,item,name,path,dur_s}` manifest next to the exports for the ffprobe check. This renders the app's in-memory state including unsaved edits — do not `file.save` a `dirty:true` project you did not edit; report that it is unsaved and let the user save. For the batch script, `--out-dir` sets the staging folder while names stay derived; manifest `output` is ignored unless `--explicit-outputs`. **If the app is closed**, for each `{sequence, output, preset}` run `sequence.open item=<sequence> --project <project> --save --compact`, then `export <output> --preset <preset> --project <project> --compact`. Presets: `YouTube 1080p Full HD` for 16:9, `YouTube Shorts 1080×1920` for 9:16. Use `--start/--end` for a 3 s QC clip first.
8. Probe every export with ffprobe: h264, expected width×height, 60/1, AAC audio, duration ≈ source/sequence. Fix path/preset/offline media before the full run.
9. For a full batch, run the export as a tracked background job with completion notification (the terminal tool rejects `nohup`/`&` wrappers) and poll its log; headless 1080p60 software encoding is slower than real time — budget minutes per clip, not seconds. When the job folder is on `G:/My Drive`, set the export `path` to a local scratch folder, then `cp` the MP4 into `export/` and the SRT into `subtitle/` (same stem) and compare size/MD5 again after ~1 min: files exported straight onto the Drive mount have vanished minutes later, and `exportMedia` can report `bytes: 0` for them.

## Audio-only corrections

Open [audio-only re-export](references/audio-only.md) for level fixes with locked picture and captions.
Copy the video stream, verify each section and back up the original before replacement.

## Verify
- `inspect project` counts and one `inspect sequence` per aspect.
- A 3 s QC export probes at the right size/fps with audio, no `offlineMedia`.
- Full exports exist with non-zero bytes (check the file on disk, not only the `exportMedia` result) and ffprobe duration close to the timeline; re-list `export/` and `subtitle/` right before reporting, and confirm every MP4 has its same-stem SRT.
- Batch close-out: `scripts/batch_closeout_check.py` exits 0 (no STALE/missing MP4, no missing same-stem SRT, no "ๆ"-start cue), or each open item it prints is in the Thai summary.
- After a subtitle import: `sequence.open` each target sequence, `captions.list` its `TH Subs` track, and confirm the cue count equals the SRT and the style is size 56 for 16:9/1056/864 and 46 for 608/1312 with margin 0.1706 and lineSpacing 2.0 for 16:9 and the tested 9:16 style (1056/864 bottom 0.4302/size 56/outline 6/lineSpacing 2.0; 608/1312 top 0.2814/size 46/outline 8/lineSpacing 2.0) for 9:16; 0.683 bottom is clamped to 0.45; no fixed margin that lands on the face. Render one frame per layout and check the text is inside the frame and not over the HUD/VTuber or the face.

## Pitfalls
- MP4s in `export/` do not prove the delivery is current. An export older than the last subtitle or card fix is stale, because exports are snapshots of the timeline at render time. Compare each MP4's time with the project save time.
- Descript turns LoL champion names into English look-alikes ("Chain" for Shen). It also splits "ๆ" onto a new cue. Fix both before import; leave unsure names (Timo, Devia, Mortikaiser) on the listen list.
- The user's centered, ~29%-wide card can cover the scoreboard. That follows the user's reference image, so report it and do not move the card.
- 9:16 two-pane layout (game top 1056 px, VTuber bottom 1080×864, no blur) is the channel standard: repo skill `filmcraft-square` Mode B. With a baked-in avatar, the bottom pane still shows game behind the VTuber; report it as a source limit. Full-screen VTuber zoom beats (`V4 VTuber Full`, the Day 47/48 recipe) violate it in 9:16; keep zoom beats only in 16:9. For Katy404 day builds set `layout_9x16: {"two_pane": true, "game_box": [544,0,2016,1440], "avatar_cx": 2126.5, "bottom_scale": 1.2457}` (2560×1440 OBS source) in the plan for `katy404-series-workflow/scripts/build_fc_day.py`; it then places no V4 and readback expects none.
- 0.45 is the maximum bottom margin FilmCraft accepts; for 1056/864 use bottom 0.4302/size 56/outline 6/lineSpacing 2.0 (tested: text bottom ~37 px above the seam, above the face, not centered); for 608/1312 use top 0.2814/size 46/outline 8/lineSpacing 2.0 (tested: centered on the seam); 0.683 bottom is clamped to 0.45 and unusable. If the block overlaps the face, move the bottom crop down so the face is lower; never open a gap, add a blurred background, or stretch the image to buy room.
- Lead QC before the final export, from the saved `.fcproj` + SRT (read-only): `caption_lint.py` must show no spaces-between-Thai / mid-word splits; `fc_day_inspect.py` shows no V4 in 9:16; `silencedetect=n=-40dB:d=0.35` inside each kept segment finds no pause left uncut (jump-cut every pause, keep 0.12 s each side, then re-transcribe the cut audio to confirm no word was removed); for user-approved jump-cut edits apply the 0.12 s handles only there, and for real-time/no-jump-cut edits verify the protected footage is continuous at 1x with no internal gaps or retiming (intentional pauses and summon animations are not QC failures). Catching timing errors after export costs a full re-render.
- Dialogue chain `lim_threshold -1.5 / output +1.5` lands true peak ≈ −0.9 dBTP after the BGM/SFX sum; `lim_threshold -2.5 / output 1.0` keeps the export ≤ −1 dBTP. Re-measure I/TP on the MP4 either way.
- When a teammate accepts QC fixes in chat, verify the files actually changed (mtime, lint, readback) before reporting progress; an acknowledgement is not a fix. If nothing changed and the user approves, do the fix yourself with a backup rather than re-asking the teammate.
- This skill folder is a junction into `D:\filmcraft-skill-editer\skills\filmcraft-project-export` (the repo is the source of truth). Edits made with `skill_manage` land in the repo, so also update `wiki/index.md` when the skill's scope changes, and commit only when asked.
- The 9:16 preset is spelled `YouTube Shorts 1080×1920` with the multiplication sign; `1080x1920` fails with "no export preset named". The 16:9 preset is `YouTube 1080p Full HD`.
- `inspect sequence` has no id argument — it always shows the active sequence. Open the sequence first; `sequence.open` without `--save` does not persist for the next CLI process.
- `--save-as` overwrites an existing `.fcproj` without asking; check `exists` first.
- The Project panel item count mixes `Movie` and `Sequence`; count by `type` in `inspect project` before deleting or reporting.
- `timeline.place` adds the linked video and audio; the audio track is not empty just because you placed V1.
- When trimming the head of a linked V1/A1 clip, `timeline.trim` with `mode:"regular"` advances the clip on the sequence and leaves a gap. After a regular in-trim, move the linked pair back to frame 0 with `timeline.move` (`linked:true`, `insert:false`), then inspect both tracks' `startFrame`, `sourceIn`, and `sourceOut`; otherwise a zoom overlay may hide the gap at the opening while the audio still starts late.
- After `file.exportMedia`, run `check.py <output> --platform youtube --content`; AAC encoding can lift true peak above the mix (measured +1.2 dB). Set `settings.effects.loudness.true_peak_dbtp` to −2.5; if the row still fails, lower that ceiling and re-export. Lowering the LUFS target alone did not move the peak.
- Do not assume the full clip is correctly framed in 9:16: a placed 16:9 clip is letterboxed; the vertical timeline still needs its own reframe/framing pass.
- Pass `hardwareEncoding:"auto"` to `file.exportMedia`: on this NVIDIA machine it uses NVENC at ~50–75 fps for plain 1080p60 cuts (≈2 min per 2-min clip), versus far slower software encode; the result's `encoder` field confirms which ran. GPU rendering is a separate switch (`settings.gpuRendering:"auto"`; presets ship `off`), so check `render_fps` too.
- A background `terminal` job does not inherit the foreground `$TMPDIR`; reference scripts/logs by absolute path (`C:/Users/<user>/AppData/Local/hermes/cache/scratch/...`) or the job fails with "can't open file".
- Audio-only re-export is not a re-export: if the timeline itself changed, fix the timeline and export it. Applying a gain to the old MP4 keeps the old picture and ships a stale edit.
- Check loudness per section after an audio-only re-export, not just the overall number; an overall gain that lands on target can still leave a hook hot or a body cold.
- Set the limiter about 0.5 dB below the true-peak target when the encode is AAC, because encoding overshoots true peak; measure the delivered file, not the filter graph.
- Test a `volume` expression containing functions on a 2 s sample before a long render — expression parse errors surface at graph build, after the job has already started.
- A −14 LUFS export target can land 0.4–0.8 dB quieter on some sources (measured −14.4…−14.8 with `ebur128=peak=true`); report the measured I/TP per file rather than claiming −14 for all.
- Software encode is slow; a 3 s QC at ~14 s does not mean a 100 s export is 14 s. Measure on a real length or run detached. With burned-in captions and 2560×1440 60 fps sources plus zoom/crop layers, headless render can drop to ~5 fps (~10 min per 53 s file); run it in the background and check the log instead of blocking the tool call.
- Before running any script in a shared job folder, read it: another agent may already have written a file with the same name (e.g. an export loop that also exports 9:16). Name your own scripts with an agent prefix.
- A copy of the `.fcproj` in another folder renders `MEDIA NOT FOUND` (media paths are project-relative). Test on a copy in the same folder, or test structure only.
- A project opened from `_backup` can report 77 missing media even though the originals are in the job folder; media paths resolve from the project's own folder. Copy it into the job folder before `file.open`, then re-open.
- `import_srt_filmcraft.py` defaults to 56 / 0.1706 / lineSpacing 2.0 (16:9) and the tested 9:16 style (1056/864 bottom 0.4302/size 56/outline 6/lineSpacing 2.0; 608/1312 top 0.2814/size 46/outline 8/lineSpacing 2.0). For 9:16, pass `--layout 1056x864` or `608x1312` (or explicit anchor/margin/size/outline; an old `--margin 0.19` or `0.45` now sits too high); 0.683 bottom is clamped to 0.45 and unusable; if it overlaps, move the bottom crop down.
- `captions.list` is scoped to the active sequence. `sequence.open` the target before `captions.list --track`; otherwise a valid track can fail with "no such caption track".
- Exporting through `--bridge` renders the live app's in-memory state, including unsaved user edits (deleted/trimmed timelines). Re-read the sequence list from `inspect project --bridge` right before building the export JSONL, report the count actually rendered, and do not `file.save` the user's dirty project without asking. `hardwareEncoding:"auto"` uses NVENC: about 2 min per 1–2.5 min 1080p60 clip.
- Background `terminal` jobs get a different `$TMPDIR` than foreground calls; pass absolute script/log paths or the job fails with "can't open file" while still printing your trailing `echo`.
- To burn captions and write a sidecar in one pass: `exec file.exportMedia '{"path":...,"preset":"YouTube 1080p Full HD","burnCaptions":true,"captionSidecar":"srt","wait":true}'`.
