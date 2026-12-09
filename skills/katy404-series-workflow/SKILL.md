---
name: katy404-series-workflow
description: Use when editing a Katy404 rice day, build to close-out.
version: 0.1.0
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

## Steps

### A. Build the day (Day 46 standard)

0. Pre-flight: the `G:` footage folder must be in FilmCraft Settings → Folder list (the user adds it), and the `descript` MCP must be signed in; test both before building.
1. Set `JOB` to the user's footage folder, e.g. `G:/My Drive/FilmCraft/Katy404/Minecraft/วันที่ 48 ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404` (older days: `G:/My Drive/Projects/Katy404/Mincecraft_100_day/...`). Reuse an existing `.fcproj` there; if it exists only in `C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/`, copy it into `JOB`.
2. Read `SK/references/filmcraft-day-edit.md` (cut list, 6 speech beats, track table, layout math, audio, caption placement, export).
3. Copy `SK/templates/day46-filmcraft-plan.json` to `$JOB/katy404_day<N>_plan.json`, set paths, segments, beats and avatar boxes measured on this day's frame, then run:
   ```bash
   python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/build_fc_day.py" "$JOB/katy404_day<N>_plan.json" --dry-run
   python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/build_fc_day.py" "$JOB/katy404_day<N>_plan.json"
   ```
   Exit 0 built + read back, 1 CLI/readback failure, 2 bad plan (incl. black-edge layout), 3 project exists.
4. Binding user rules: one project / two sequences (no separate projects, no 1:1); landscape first; open on "สวัสดี", drop menu + "1 2 3", cut pauses, end after "บ๊ายบาย"; captions Mitr Bold 56, outline 6, one line ≤14 code points, margin 0.19 (16:9) / 0.45 (9:16), exactly one `TH Subs` per sequence. `Short 9x16` layout: the user's latest choice wins. Day 47/48 style = game top, VTuber band bottom, plus a full-screen VTuber layer (V4) on zoom beats; the team-noted alternative is two layers only (game y 0–1056, VTuber pane 1080×864, no blur, `filmcraft-square` Mode B). Ask when the brief names neither.
4b. Day 47 style retention pass (Day 48: 61.3 s → 48.85 s): jump-cut every pause, ~9 zoom beats of ~3 s each with SFX alternating pop (−10 dB) / whoosh (−12 dB) from beat 1, same BGM at −21 dB with 12 f / 96 f fades, dialogue +12 dB + `dynamics_rack`, numbers in captions as digits ("48", "2,490", "10K"). Values and the 14-segment / 9-beat table: `SK/references/day48-day47-style.md`.
4c. Captions must follow speech: re-time to word onsets after every re-cut and check first-cue offset ≤ 0.05 s against the audio before export; a missing `TH Subs` track in an export is a fail, not a warning.
5. Team split (channel filmcraft-edite): hermes `Main 16x9`, Antigavity `Short 9x16`, chatgpt Descript SRT into both, opencode build/import/export, claude brief + final QC. Edit only your own sequence; back up first.

### B. Close-out (after the LAST change)

A QC from before the last change (caption size, re-split, re-export) or the exporter's own numbers does not count. Worked example: `SK/references/day46-closeout.md`.

1. Project readback:
   ```bash
   python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/fc_day_inspect.py" "$JOB/katy404_day<N>.fcproj"
   ```
   Both sequences same frames, one `TH Subs` each with size/margins above. MD5 equal to the Shared master if one exists; every media path in the project points into `G:`.
2. File QC, once per MP4 (use `exports/9x16` for the vertical file):
   ```bash
   python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/katy404-series-workflow/scripts/closeout_qc.py" "$JOB/Katy404_Day<N>_16x9_56.mp4" --compare-dir "C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/16x9" --strip-dir "C:/Users/pc-server/AppData/Local/hermes/cache/scratch/day<N>_closeout"
   ```
   Exit 0 = PASS: h264/aac, 1920×1080 / 1080×1920, −14±0.5 LUFS, true peak ≤ −1, no black, MD5 equal to the Shared export.
3. Look at each `<name>_capband.png` (tile n = second n, row-major): every cue whole and clear of face, hotbar and hearts. Report touching cues with their second; at the 0.45 clamp they cannot go higher, so list them as open.
4. Job folder holds the final MP4s and `.fcproj`. From Day 48 the finals go straight into `$JOB/exports/` as `Katy404_Day<N>_16x9_final.mp4` / `_9x16_final.mp4`, each with a `.srt` sidecar; older exports move to `$JOB/_backup/exports_old_<stamp>/`. Day 46 convention: deliver only the last version (`_56` = caption-size-56 export; older `_final`, `_subs_v2`, … stay in Shared). Note SRTs/scripts left only in Shared.
5. A file on `G:/My Drive` is not proof of online sync: check the Drive web page or report "not verified". YouTube upload is the user's step.
6. `git -C C:/Users/pc-server/Desktop/filmcraft-skill-editer status --short skills/` → list uncommitted skills; commit only when asked.
7. Write the summary in plain Thai from `SK/templates/project-summary-th.md` (8 sections: งานที่ได้รับ, ผลงานที่ส่งมอบ, สิ่งที่ตัดต่อ, ซับไทย, สิ่งที่เปลี่ยนระหว่างทาง, สกิลและเอกสาร, ใครทำอะไร, ที่ยังเปิดอยู่). Name who measured any number you did not measure yourself.

## Verify

- `fc_day_inspect.py` shows both sequences at the same frame count with one `TH Subs` each (size 56, margin 0.19 / 0.45).
- `closeout_qc.py` exits 0 and prints `PASS` for both MP4s; Day 46: 3470 f, 57.83 s, −14.1 LUFS, TP −1.6, 0 black.
- The capband strips are checked; every open item is in the summary.
- Day 47 style: both MP4s share one duration (Day 48: 48.85 s, 60 fps, −14.1 LUFS, 0 black) and the first cue starts within 0.05 s of "สวัสดี".

## Pitfalls

- Day 46 shipped with no independent QC after the size-56 re-export; run Close-out after every last change, by someone other than the exporter.
- One sampled 9:16 frame hides HUD overlap: Day 46 cues touch the hearts row for ~24–37 s, not only `2,450` at 28 s.
- Caption size history 64/72 → 16 (unreadable) → 56; keep 56 unless the user states a new size.
- Avatar boxes and HUD position are per recording; re-measure each day.
- An open FilmCraft window overwrites a headless `--save`; build headlessly only when no window holds the file.
- Spoken slips stay as spoken (Day 46 says "วันที่ 45"); flag them, do not fix.
- Day 48: first Main shipped with no captions; Descript cues then led speech by 2–4 s; the Short MP4 came out truncated after an app timeout. `ffprobe` every MP4 (duration = sequence length) and render a caption frame before delivery.
- Day 48 final true peak hit −0.3 dB (target ≤ −1); `closeout_qc.py` will flag it — report it, or re-export with headroom.
- Using a local recogniser only for word onsets still breaks the Descript-only rule; disclose it in the summary.
- Backup folder names use the Thai year (`25691209`); quote the real `_backup` listing, not a remembered name.
