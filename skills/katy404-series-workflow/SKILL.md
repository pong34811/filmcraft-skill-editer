---
name: katy404-series-workflow
description: Use when editing a Katy404 rice day, build to close-out.
version: 0.3.3
author: Hermes
metadata:
  hermes:
    tags: [FilmCraft, Katy404, Video Editing, Thai Subtitles]
---

# Katy404 Rice Series Day (FilmCraft)

One day of the Katy404 "ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม" series in FilmCraft: build one `.fcproj` with `Main 16x9` + `Short 9x16` from a plan JSON (Day 46 standard), export both, then close out with a final QC and a Thai whole-project summary. Thai text comes from Descript MCP only (`filmcraft-thai-subtitles`); export details are in `filmcraft-render-video`.

Skill dir: `C:\Users\pc-server\Desktop\filmcraft-skill-editer\skills\katy404-series-workflow` (below: `SK`).

## When to use

- "ตัดต่อคลิป Katy404 วันที่ N" / "ตัดแนวนอน/แนวตั้งตามโปรเจค katy404_day46".
- "สรุปงานตัดต่อ ... ทั้งโปรเจกต์", "ปิดงานวันที่ N", "QC รอบสุดท้าย".
- "ตัดแนวนอนและแนวตั้งตามสไตล์ Day 47 / Day 48" (worked example: `SK/references/day48-day47-style.md`).
- "เรียนรู้โปรเจกต์ Day 57", "แก้ปัญหา Day 57" — incident analysis: `SK/references/day57-lessons.md`.
- "export เป็น _review ก่อน" / "เปลี่ยนเป็น _final ไม่ต้อง render ใหม่" — the review→final handoff gate (Step C).

## Steps

### A. Build the day (Day 46 standard)

0. Pre-flight: the `G:` footage folder must be in FilmCraft Settings → Folder list (the user adds it), and the `descript` MCP must be signed in; test both before building.
1. Set `JOB` to the user's footage folder, e.g. `G:/My Drive/FilmCraft/Katy404/Minecraft/วันที่ 48 ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404` (older days: `G:/My Drive/Projects/Katy404/Mincecraft_100_day/...`). Reuse an existing `.fcproj` there; if it exists only in `C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/`, copy it into `JOB`.
2. Read `SK/references/filmcraft-day-edit.md` (cut list, 6 speech beats, track table, layout math, audio, caption placement, export).
3. Copy `SK/templates/day46-filmcraft-plan.json` to `$JOB/katy404_day<N>_plan.json`, set paths, segments, beats and avatar boxes measured on this day's frame, then run:
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/build_fc_day.py" "$JOB/katy404_day<N>_plan.json" --dry-run
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/build_fc_day.py" "$JOB/katy404_day<N>_plan.json"
   ```
   Exit 0 built + read back, 1 CLI/readback failure, 2 bad plan (incl. black-edge layout), 3 project exists.
4. Binding user rules: one project / two sequences (no separate projects, no 1:1); landscape first; open on "สวัสดี", drop menu + "1 2 3", cut pauses, end after "บ๊ายบาย"; captions Mitr Bold 56, outline 6, one line ≤14 code points, lineSpacing 2.0, margin 0.1706 (16:9) / bottom 0.4302/size 56/outline 6 (9:16 standard 1056/864; tested: text bottom ~37 px above the seam, above the face, not centered); for 608/1312 use top 0.2814/size 46/outline 8 (tested: centered on the seam); 0.683 bottom is clamped to 0.45, exactly one `TH Subs` per sequence. `Short 9x16` layout: the user's latest choice wins. Day 47/48 style = game top, VTuber band bottom, plus a full-screen VTuber layer (V4) on zoom beats; the team-noted alternative is two layers only (game y 0–1056, VTuber pane 1080×864, no blur, `filmcraft-square` Mode B). Ask when the brief names neither.
4b. Day 47 style retention pass (Day 48: 61.3 s → 48.85 s): jump-cut every pause, ~9 zoom beats of ~3 s each with SFX alternating pop (−10 dB) / whoosh (−12 dB) from beat 1, same BGM at −21 dB with 12 f / 96 f fades, dialogue +12 dB + `dynamics_rack`, numbers in captions as digits ("48", "2,490", "10K"). Values and the 14-segment / 9-beat table: `SK/references/day48-day47-style.md`.
4c. Captions must follow speech: re-time to word onsets after every re-cut and check first-cue offset ≤ 0.05 s against the audio before export; a missing `TH Subs` track in an export is a fail, not a warning. Never split cue times by character count. Measure them on the edited audio with forced alignment (Day 53, `SK/references/day53-closeout.md`):
   ```bash
   uv run --group align python "$SK/scripts/align_cues_to_edit.py" --media "$JOB/export/Katy404_Day<N>_9x16_final.mp4" --cues "$JOB/_work/day<N>_cues_spoken.json" --out "$JOB/katy404_day<N>_th.srt" --old "<previous srt>"
   ```
   The cue list is everything audible in the edit, in order, as `[spoken form, cue text|null]`. To find words that the cuts removed, re-transcribe the **export**, not the source. Exit `2` means at least one displayed cue has mean CTC confidence `< 0.45` and needs a listening check (not a crash/error; exit `0` ok, exit `1` bad input). Then replace `TH Subs` live in both sequences (`filmcraft-thai-subtitles/scripts/import_srt_filmcraft.py --live --sequence <id> --replace`) and re-export both.
5. Team split (channel filmcraft-edite): hermes `Main 16x9`, Antigavity `Short 9x16`, chatgpt Descript SRT into both, opencode build/import/export, claude brief + final QC. Edit only your own sequence; back up first.

### B. Close-out (after the LAST change)

A QC from before the last change (caption size, re-split, re-export) or the exporter's own numbers does not count. Worked example: `SK/references/day46-closeout.md`.

1. Project readback:
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/fc_day_inspect.py" "$JOB/katy404_day<N>.fcproj"
   ```
   Both sequences same frames, one `TH Subs` each with size/margins above. MD5 equal to the Shared master if one exists; every media path in the project points into `G:`.
2. File QC, once per MP4 (use `export/` for the vertical file; SRTs in `subtitle/`):
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/closeout_qc.py" "$JOB/Katy404_Day<N>_16x9_56.mp4" --compare-dir "C:/Users/pc-server/OpenBot/Shared/filmcraft/export" --strip-dir "C:/Users/pc-server/AppData/Local/hermes/cache/scratch/day<N>_closeout"
   ```
   Exit 0 = PASS: h264/aac, 1920×1080 / 1080×1920, −14±0.5 LUFS, true peak ≤ −1, no black, MD5 equal to the Shared export.
3. Look at each `<name>_capband.png` (tile n = second n, row-major): every cue whole and clear of face, hotbar and hearts. Report touching cues with their second; keep the standard bottom margin 0.4302 and list them as open; the text is not centered (test: ~37 px above the seam at size 56); for 608/1312 use top 0.2814/size 46/outline 8.
4. Job folder holds the final MP4s and `.fcproj`. From Day 48 the finals go straight into `$JOB/export/` as `Katy404_Day<N>_16x9_final.mp4` / `_9x16_final.mp4`, each with a `.srt` sidecar; older exports move to `$JOB/_backup/exports_old_<stamp>/`. Day 46 convention: deliver only the last version (`_56` = caption-size-56 export; older `_final`, `_subs_v2`, … stay in Shared). Note SRTs/scripts left only in Shared.
5. A file on `G:/My Drive` is not proof of online sync: check the Drive web page or report "not verified". YouTube upload is the user's step.
6. `git -C C:/Users/pc-server/Desktop/filmcraft-skill-editer status --short skills/` → list uncommitted skills; commit only when asked.
7. Write the summary in plain Thai from `SK/templates/project-summary-th.md` (8 sections: งานที่ได้รับ, ผลงานที่ส่งมอบ, สิ่งที่ตัดต่อ, ซับไทย, สิ่งที่เปลี่ยนระหว่างทาง, สกิลและเอกสาร, ใครทำอะไร, ที่ยังเปิดอยู่). Name who measured any number you did not measure yourself.

### C. Review → final handoff (_review → _final)

Day exports ship as a pair: `Katy404_Day<N>_16x9_review.mp4` + `.srt` and `Katy404_Day<N>_9x16_review.mp4` + `.srt`. `_review` = exported and technically valid, not approved; `_final` = the user has listened to the captions and confirmed the content. Renaming is the whole step — the burned-in pixels are already in the MP4, so a rename changes nothing about the picture; a re-render is needed only when the content changes (caption text/timing, cut, split, overlay, layout, audio gain).

Rename only when ALL hold: `closeout_qc.py` exits 0 on both review MP4s (h264/aac, size, fps, equal frame counts, −14±0.5 LUFS, TP ≤ −1, no black); both MP4s share one frame count (one cut, not two edits); one SRT for both aspects that is md5-identical beside each MP4 and matches the SRT imported into the project; every open item closed by ear or frame (zombie 11–17 s, the 1,000 vs 10,000 numeral at 24–26 s, the 6 zoom beats on speech — a spoken number is never trusted from ASR, and a wrong digit forces a re-export); nothing edited in the project after the export; and the user's own QC signed off. Full runbook, SRT pairing check and traps: `SK/references/review-final-handoff.md`.

- If a gate fails: fix the content, re-export both aspects with `file.exportMedia` (`burnCaptions:true`, `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}`), re-run QC, then rename. Never ship `_final` with a caveat.
- Day 55 evidence: 3564 f / 59.413 s each, −14.1 LUFS, TP −1.3, 0 black → PASS; both export SRTs md5 `7aec5d03…` (67 cues) but the job-folder `katy404_day55_th_review.srt` was 4479 bytes with a different md5 — same cue count, different bytes, so the sidecar is not proof it is the baked one.

## Verify

- `fc_day_inspect.py` shows both sequences at the same frame count with one `TH Subs` each (size 56, lineSpacing 2.0, 0.1706 / bottom 0.4302 (standard 1056/864; tested ~37 px above the seam, not centered); 608/1312 top 0.2814/size 46/outline 8; 0.683 clamped.).
- `closeout_qc.py` exits 0 and prints `PASS` for both MP4s; Day 46: 3470 f, 57.83 s, −14.1 LUFS, TP −1.6, 0 black.
- The capband strips are checked; every open item is in the summary.
- Day 47 style: both MP4s share one duration (Day 48: 48.85 s, 60 fps, −14.1 LUFS, 0 black) and the first cue starts within 0.05 s of "สวัสดี".
- Review → final: after a green gate, renaming leaves both MP4 MD5s unchanged and `export/` holds exactly four files (2 MP4 + 2 SRT); `closeout_qc.py` still exits 0 on the `_final` names.

## Pitfalls

- Day 46 shipped with no independent QC after the size-56 re-export; run Close-out after every last change, by someone other than the exporter.
- One sampled 9:16 frame hides HUD overlap: Day 46 cues touch the hearts row for ~24–37 s, not only `2,450` at 28 s.
- Caption size history 64/72 → 16 (unreadable) → 56; keep 56 unless the user states a new size.
- Avatar boxes and HUD position are per recording; re-measure each day.
- An open FilmCraft window overwrites a headless `--save`; build headlessly only when no window holds the file.
- Spoken slips stay as spoken (Day 46 says "วันที่ 45"); flag them, do not fix.
- Day 48: first Main shipped with no captions; Descript cues then led speech by 2–4 s; the Short MP4 came out truncated after an app timeout. `ffprobe` every MP4 (duration = sequence length) and render a caption frame before delivery.
- Day 48 final true peak hit −0.3 dB (target ≤ −1); `closeout_qc.py` will flag it — report it, or re-export with headroom.
- Using a local recogniser only for word onsets is timing only, not a text source; disclose it in the summary.
- Day 50: a teammate found no Descript transcribe tool and the `descript` MCP server showed "not connected"; another Descript MCP server instance (`editor_descript_*`) worked. Upload only the source audio (`ffmpeg -vn -c:a copy src.m4a`, ~1.6 MB) with `import_media` direct upload + `add_compositions`, PUT it, `wait_for_job`, then `export_transcript srt`: about 30 s total instead of uploading a 300 MB MP4.
- Day 50 (69.8 s → 52.95 s, 20 segments, 65 cues): if the last zoom beat leaves < 1.5 s to the end, extend it to the end instead of adding a sub-second beat. FilmCraft headless export ran at ~5 fps (~10 min per 53 s file); launch it in the background.
- Day 51: Descript `import_media` refused with "Insufficient media minutes" (account quota, not sign-in). Text then came from local faster_whisper (large-v3/large-v2/medium per speech chunk, `_work/asr_windows.py`), words where models disagree left uncaptioned, cue times split by code points inside silencedetect chunks (`_work/make_plan_day51.py` builds segments + SRT + beats + plan in one go). Disclose it and offer a Descript redo once minutes are topped up.
- Day 51 OBS capture has no black window bars, so the HUD sits lower and margin 0.19 touches the armour/hearts row in 16:9 (worse on 1.2× zoom beats). Do not raise it (0.33 was rejected, next line). With `avatar_cx` 2145 the 9:16 bottom band showed hotbar icons at its left edge; 2185 clears them. Fix these live via the bridge (`scripts/katy404_day51_live_fix1.jsonl`), then render stills from a fresh `--copy`.
- Day 51: the user rejected the 16:9 margin 0.33 ("ตำแหน่ง subtitle ผิด") and asked for the earlier position: keep that position (now margin 0.1706 with lineSpacing 2.0) even when it touches the HUD; report the overlap instead of moving captions.
- Day 51: two MP4s that FilmCraft exported straight into `G:/My Drive/.../export` vanished minutes later (`exportMedia` once reported `bytes: 0`). Export to a local scratch folder, then `cp` into `export/` and compare MD5 after ~1 min.
- Day 52 (55.3 s → 40.78 s, 16 segments, 49 cues): no Descript tool was loaded in the session, so text came from local faster_whisper again (`_work/make_plan_day52.py`, built from the Day 51 script; a false-start repeat was dropped). Code-point-proportional cue times drifted up to 0.75 s late on long chunks (numbers like "2,530", "10K"); re-time every cue start to the large-v3 word onset − 0.03 s (`words_large_v3.json` mapped through the segments) before export, then replace the track live (delete `C1` → `captions.import` → `captions.setStyle C1`, `scripts/katy404_day52_live_fix1_retime_subs.jsonl`). Bridge export ran at ~3.5 fps (~11.5 min per 41 s file); check progress with `jobs.list`, cancel with `jobs.cancel`, and don't change the sequence until the job finishes.
- Day 53 (80.5 s → 63.3 s, 16 segments, 9 beats; full log `SK/references/day53-closeout.md`): Descript quota was empty again, so text came from local ASR. Cue times split by character count were off by > 0.25 s on 30 of 65 cues (1–2 s late at 34–46 s), and the user reported "ซับไม่ตรงเสียง". `align_cues_to_edit.py` on the export fixed it. The jump cuts had also removed real words ("แต่พอ", "ยอดผู้ติดตามของเคที"), so captions showed words nobody hears. Subtitle only what the export says, and offer to widen the cut if the sentence loses meaning.
- Day 53: the 2560×1440 OBS recording had 44 px of black at the top, which showed as a 34 px bar on 16:9 `fitToFrame` game shots. Run `cropdetect` on the source before building, and if it finds a bar, scale V1 by 1080 ÷ visible height and shift it. Use `cropdetect=24:2:1` per frame, because `reset=0` reports the union of the whole file and hides bars.
- `build_fc_day.py` refuses a plan whose `captions.lineSpacing` is missing or below 1.8, because FilmCraft would cut Thai tone marks.
- Day 53: the bridge rejected the user-env `FILMCRAFT_CONTROL_TOKEN` ("control authentication failed"). Load it from `%LOCALAPPDATA%\hermes\filmcraft-control-token` for each CLI call.
- OpenBot chat attachments are capped at 100 MB and the finals are ~150 MB. For a "เปิดคลิปให้ดู" request, attach a preview copy (`h264_nvenc -rc vbr -b:v 7M -maxrate 9M`, ~54 MB for 63 s) and point to the full files in `export/`.
- Backup folder names use the Thai year (`25691209`); quote the real `_backup` listing, not a remembered name.
- Day 54 (99.5 s → 84.65 s, 20 segments): `build_fc_day.py` now takes `layout_9x16.two_pane: true` (game 1080×1056 top, VTuber 1080×864 bottom, no V4 full-screen beats = channel standard). For a 2560×1440 OBS frame: `game_box [544,0,2016,1440]`, `avatar_cx 2126.5`, `bottom_scale 1080/867`. Jump-cut every pause with silencedetect −40 dB ≥ 0.35 s keeping 0.12 s each side, then rebuild captions on the edited audio; a VAD chunk can end mid-phrase and both ASR engines drop its tail ("อัพคอนเทนต์เยอะ"), so diff the new text against the previous transcript before importing.
- Day 54: two headless exports run in parallel gave different mixes from the same tracks (16:9 +1.5 dB, true peak +12.6; 9:16 TP −0.1). Master one audio track (`loudnorm I=-14 TP=-1.5` two-pass) and mux it into both MP4s with `-c copy`, then run `closeout_qc.py` on each.
- An SRT beside an MP4 is not proof it is the baked one: same cue count can still be different text/timings (Day 55: 67 cues both, but 4211 vs 4479 bytes and different md5).
- Renaming `_review` → `_final` after a caption, cut or layout change ships the old burned text under the final name; re-export both aspects and re-run QC first.
- An older `_preview` (no burned captions, often near −11 LUFS) left in `export/` is not a deliverable — move it out or delete it before the folder is called final.
- Day 57 incident analysis and recovery steps: `SK/references/day57-lessons.md`; load it for wrong-source, count-in, subtitle, handoff, or export-delay diagnosis.
