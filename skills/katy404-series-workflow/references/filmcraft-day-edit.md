# FilmCraft day edit — Katy404 Day 46 standard (16:9 + 9:16)

The user's approved FilmCraft result for the rice series is
`C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/katy404_day46.fcproj`
(`Main 16x9` = item 12, `Short 9x16` = item 19). Original builder:
`Shared/filmcraft/scripts/build_day46_unified.py`. `scripts/build_fc_day.py` with
`templates/day46-filmcraft-plan.json` rebuilds it clip for clip (rendered frames md5-identical).
Exports of this state: `export/Katy404_Day46_16x9_56.mp4`, `export/Katy404_Day46_9x16_56.mp4` (SRTs in `subtitle/`).

## User decisions (binding, 2026-12-06)

- One `.fcproj` per day: `Main 16x9` (1920×1080) + `Short 9x16` (1080×1920) at the source fps (60).
  No separate landscape/portrait project files.
- "2 square" = those two sequences in one project. A 1080×1080 rebuild was rejected (landscape stays
  16:9, portrait 9:16). Build 1:1 only when the user writes 1:1 / 1080×1080.
- Landscape first, then portrait. Both share one cut list and one SRT.
- Keep FilmCraft open on screen with the project loaded so the user can watch the edit.
- Thai text from Descript (Whisper fallback only if Descript cannot be used), resegmented per `filmcraft-thai-subtitles`: one line, ≤14 code points,
  ~≤1.5 s per cue. A two-line split ("shortsubs") was rejected: redo by the skill, never wrap.
- Caption style: Mitr Bold **56**, white, outline 6 black, no box, bottom centre; lineSpacing 2.0, margin 0.1706 (16:9),
  bottom 0.4302/size 56/outline 6 (9:16 standard 1056/864; tested: text bottom ~37 px above the seam, above the face, not centered); for 608/1312 use top 0.2814/size 46/outline 8 (tested: centered on the seam); 0.683 bottom is clamped to 0.45. The user set 56 after size 16 proved unreadable.
- Replacing captions = delete the old track; exactly one `TH Subs` per sequence.
- The Day 46 standard has no title overlay; add graphics only when asked.

## Cut (retention)

Source `2026-12-06 09-52-02.mp4`: 2560×1440, 60 fps, 74.38 s (4463 f) → 3470 f = 57.833 s.
Segments (source frames): `[416,552] [577,815] [847,916] [935,1440] [1479,2155] [2191,2553]
[2580,2606] [2743,2939] [3070,4103] [4123,4352]`.

- Head: drop menu + "1 2 3" count-in. Drafts that started at 3.78 s kept "สอง" (3.84–4.92 s) and
  "สาม" (5.58–6.29 s); the approved cut opens at 6.93 s, greeting "สวัสดี" at 7.01 s. Transcribe the
  first speech chunks in isolation to find the count-in.
- Middle: remove every pause between lines — Day 46 dropped 9 gaps of 0.32–2.28 s. Keep a short
  piece that carries a word (0.43 s "นี่ๆ").
- Tail: end right after "บ๊ายบาย" (last cue ends 57.68 s; the edit ends 57.83 s).

## Beats: zooms + SFX (record frames, 60 fps)

| Beat (speech) | Frames | Seconds | SFX |
|---|---|---|---|
| greeting "สวัสดีทุกๆคน…" | 0–136 | 0–2.27 | pop at start |
| day line "วันนี้เราอยู่กันในวันที่ …" | 374–642 | 6.23–10.70 | pop at start |
| 10K goal "…ผู้ติดตามจะถึงหนึ่งหมื่นซับ" | 792–948 | 13.20–15.80 | pop at start, whoosh at end |
| like/follow CTA "ยังไงก็สำหรับใครที่รับชม…" | 2208–2442 | 36.80–40.70 | whoosh at start |
| share CTA "หากสะดวกฝากเอาคลิป…" | 2772–2982 | 46.20–49.70 | pop at start |
| goodbye "ไว้เจอกันใหม่… บ๊ายบาย" | 3241–3470 | 54.02–57.83 | whoosh at start |

- Pop = `G:/My Drive/Projects/2.1_sfx/Pop Sound Effect.mp3`, −10 dB, ≤36 f (0.6 s); whoosh =
  `TRANSITIONSWOOSH.mp3` (same folder), −12 dB, ≤48 f (0.8 s): 7 SFX in total.
- A beat that spans a cut becomes two clips (Day 46: 6 beats → 7 clips).
- Choose beats by speech after the cut. The labels in `build_day46_unified.py` (`goal_10k`,
  `pre_harvest`…) do not match these lines; the template uses the speech labels above.

## Track layout

`Main 16x9` (1920×1080)

| Track | Name | Clips | Setting |
|---|---|---|---|
| V1 | Gameplay | 10 (segments, linked A1) | `clip.fitToFrame` → scale 75, centred: full OBS frame |
| V2 | VTuber Zoom | 7 (beats) | scale 120, position [384,216] = source box [960,540]–[2560,1440] (avatar quarter), 1.6× the base |
| V3 | Video 3 | 0 | — |
| A1 | Dialogue | 10 | clip gain +12 dB; `dynamics_rack` comp −24 dB 2.2:1 +6 dB makeup, limiter −1.5 dB, output +1.5 dB |
| A2 | SFX | 7 | `volume.level` −10 (pop) / −12 (whoosh) |
| A3 | BGM | 1 | `G:/My Drive/Projects/1.1 bgm/bgm_cute_adventure_melody_island.wav`, −21 dB, `constant_power` 12 f in / 96 f out |
| C1 | TH Subs | 60 cues | Mitr Bold 56, outline 6, margin 0.19 |

`Short 9x16` (1080×1920)

| Track | Name | Clips | Setting |
|---|---|---|---|
| V1 | Game Top | 10 | crop source box [580,180]–[1840,1300] (9:8) → scale 85.714, position [600,462.86]: top 1080×960 |
| V2 | REACTIONS | 0 | named, empty |
| V3 | VTuber Bottom | 10 | scale 148, position [−740.2,854.4], crop top 54.955 %: bottom 1080×960 band centred on avatar x = 2145 |
| V4 | VTuber Full | 7 (beats) | scale 180, position [−1017,624]: full-screen avatar; created by placing on track `"new"` |
| A1–A3 | as 16:9 | | |
| C1 | TH Subs | 60 cues | margin 0.45 (1056/864) / top 0.2974 size 46 (608/1312) |

## Layout math

Source W×H, motion anchor at the source centre; `position` = where that centre lands.

- 16:9 zoom box `[x0,y0,x1,y1]` (16:9): s = 1920/(x1−x0); position = (960 − (cx−W/2)·s, 540 − (cy−H/2)·s).
- 9:16 game box (9:8): s = 1080/(x1−x0); position = (540 − (cx−W/2)·s, 480 − (cy−H/2)·s);
  crop % left x0/W, right (W−x1)/W, top y0/H, bottom (H−y1)/H.
- Avatar band at scale b: band = 960/b source px; sy = H − band/2;
  position = (540 − (ax−W/2)·b, 1440 − (sy−H/2)·b); crop top = (H−band)/H.
- Full avatar at scale f: sy = H − (1920/f)/2; position = (540 − (ax−W/2)·f, 960 − (sy−H/2)·f).
- The visible width 1080/scale around `avatar_cx` must stay inside 0–W, or a black edge shows;
  `build_fc_day.py` refuses such a plan (exit 2).
- Re-measure on a rendered source frame each day (avatar centre x, game action, HUD). Reuse the
  Day 46 boxes only when the OBS layout is unchanged.

## Caption placement (checked on renders)

Margins below were measured at the old lineSpacing 1.25. At the current 2.0 the same places are 0.1706 (0.19), 0.4302 (0.45) and top 0.2814 (0.2974).

- 16:9 margin 0.19: one line at lower centre above hearts/XP/hotbar; on zoom beats it sits left of
  the avatar, off the face. 0.08 lands on the HUD; 0.13 covers the armour row.
- 9:16 bottom margin 0.45 (the FilmCraft maximum; 0.683 is clamped to 0.45) is not centered: at size 56 the text bottom sits ~37 px above the seam and above the face; 608/1312 uses top 0.2974/size 46/outline 8 and is centered on the seam (test center 607.5 vs seam 608). Stacked view → on the game/avatar seam above the head
  (can touch the hearts row); full-avatar beats → over the fringe, above the eyes. 0.22 covered
  mouth, eyes and mic.

## Build, show, export

1. Plan JSON → `build_fc_day.py --dry-run` → build → `fc_day_inspect.py` (both 3470 f, layout above).
2. Stills: `fc_day_inspect.py P --active "Short 9x16" --copy <scratch>/P_9x16.fcproj`, then
   `filmcraft-cli --project <copy> render --seconds S --out <png> --scale 0.5` at a beat (1.0 s), a
   HUD-heavy stacked cue (28 s) and the goodbye; inspect each with `vision_analyze`.
3. Show it: `build_fc_day.py` already opened the project in the FilmCraft window and built it there. If it
   printed `NOT VISIBLE`, fix the reason and run `filmcraft_control.py launch --project <p>`. From then on edit through the bridge only and save with `{"id":"file.save","params":{}}`.
4. Export each sequence from an active copy with a one-line job file:
   `{"id":"file.exportMedia","params":{"path":"C:/Users/pc-server/OpenBot/Shared/filmcraft/export/<name>.mp4","format":"h264","burnCaptions":true,"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}},"captionSidecar":"srt","wait":true}}`
   run as `filmcraft-cli --project <active copy> run <job>.jsonl --compact`. The software encoder
   took 1200 s per file (2.9 fps) with both jobs in parallel: run it in the background and poll.
5. QC each MP4 (commands from the Day 46 export job):
   - `ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,sample_aspect_ratio,duration -of compact <f>`
   - `ffmpeg -hide_banner -nostats -i <f> -filter_complex "[0:a]ebur128=peak=true" -f null -` → `I:` ≈ −14 LUFS, `Peak:` ≤ −1
   - `ffmpeg -hide_banner -nostats -i <f> -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null -` → no `black_start`
   Day 46: 1920×1080 and 1080×1920, 60/1, SAR 1:1, 57.833 s, −14.1 LUFS, peak −1.6 dBFS, no black,
   145 MB / 147 MB.
6. Chat attachments stop at 100 MB: give the Shared path or a smaller share copy.

## Pitfalls

- An open FilmCraft window overwrites a headless `--save` on its next save. Build or edit headlessly
  only while no window holds the file; otherwise go through the bridge.
- `render` is headless-only (`render is headless; with --bridge use the MCP render_frame tool`) and
  renders `view.active_sequence`; use an active copy, never the shared file.
- CLI path arguments must be `C:/…`; `/c/Users/…` fails with `os error 3`.
- On the bridge, send commands as `run <jsonl>` lines; `exec` is unreliable there.
- Spoken slips stay as spoken (Day 46 says "วันที่ 45"); flag them to the user instead of fixing.
- Back up a shared project to `projects/backup/<name>_before_<action>_<HHMMSS>.fcproj` before changing
  it; never rebuild a day in place (`build_fc_day.py` exits 3 on an existing file).
