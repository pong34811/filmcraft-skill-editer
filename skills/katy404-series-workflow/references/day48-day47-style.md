# Day 48 worked example — "Day 47 style" landscape + portrait (FilmCraft)

Source: `G:/My Drive/FilmCraft/Katy404/Minecraft/วันที่ 48 ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404/`
(`day48_summary.md` + the job's `scripts/*.jsonl`). The Day 47 style is the same recipe as the Day 46
standard in `filmcraft-day-edit.md` (same tracks, scales, crops, audio chain); Day 48 proves it
transfers to a new day unchanged when the OBS layout is unchanged.

## Job folder layout (2026-12 onward)

```
G:/My Drive/FilmCraft/Katy404/Minecraft/วันที่ <N> ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404/
  <OBS recording>.mp4                  source, never overwritten
  katy404_day<N>.fcproj                the one project (Main 16x9 + Short 9x16)
  katy404_day<N>_setup.jsonl           bin + import + two sequences
  katy404_day<N>_main_th.srt / _short_th.srt
  scripts/katy404_day<N>_{setup,16x9_place,16x9_fx,9x16_place,9x16_fx}.jsonl
  export/Katy404_Day<N>_16x9_final.mp4
  subtitle/Katy404_Day<N>_16x9_final.srt
  export/Katy404_Day<N>_9x16_final.mp4
  subtitle/Katy404_Day<N>_9x16_final.srt
  _qc/                                 rendered QC frames (png)
  _backup/                             old .fcproj + exports_old_<stamp>/
```

- No `exports/16x9` / `exports/9x16` subfolders any more: both finals sit in `export/`, with SRTs in `subtitle/`.
- Backup stamps on disk use the Thai year (`exports_old_25691209`,
  `katy404_day48_before_day47style_25691209-092644.fcproj`); the summary text wrote a different
  name — read the real `_backup` listing before quoting a path.

## Setup script (verbatim ids)

`file.newBin {"name":"Footage"}` → `file.import {"paths":[source, bgm, whoosh, pop], "bin":1}`
→ `file.newSequence` ×2 (`Main 16x9` 1920×1080 60.0, `Short 9x16` 1080×1920 60.0).
Item ids after import: 2 = source, 3 = BGM, 4 = `TRANSITIONSWOOSH.mp3`, 5 = `Pop Sound Effect.mp3`.
`timeline.place` times are in ticks: 254016000000 per second (4233600000 per frame at 60 fps).

## Cut (source 2560×1440, 60 fps, 61.28 s → 48.85 s)

- Dropped the pause-menu opening and the "2 3" count-in; first frame = "สวัสดี".
- Jump-cut every silence between sentences; story content kept in full.
- 14 kept segments (source frames): `[375,502] [529,765] [796,863] [877,1181] [1193,1288]
  [1333,1468] [1481,1538] [1555,1927] [1940,2173] [2186,2365] [2378,2960] [2987,3250]
  [3261,3476] [3498,3564]` → 2931 record frames.

## Zoom beats + SFX (record frames)

| # | Frames | SFX at start |
|---|---|---|
| 1 | 0–144 | pop |
| 2 | 200–380 | whoosh |
| 3 | 611–791 | pop |
| 4 | 937–1117 | whoosh |
| 5 | 1382–1562 | pop |
| 6 | 1744–1924 | whoosh |
| 7 | 2141–2321 | pop |
| 8 | 2544–2724 | whoosh |
| 9 | 2755–2931 (end) | pop |

- 9 beats of ~180 f (3 s), SFX alternating pop/whoosh starting with pop; pop −10 dB 36 f, whoosh
  −12 dB 48 f. Beats split at cuts → 18 clips on the zoom track.
- First-round rule (still valid for picking beats): punch in only where the voice/line shows a real
  reaction; later rounds added a beat every few seconds for retention (QC asked for a light zoom
  every 5–8 s).

## Tracks (identical numbers to Day 46)

`Main 16x9`: V1 Gameplay (`clip.fitToFrame`), V2 VTuber Zoom (scale 120, position [384,216]),
A1 Dialogue, A2 SFX, A3 BGM.
`Short 9x16`: V1 Game Top (crop L 22.656 R 28.125 T 12.5 B 9.722, scale 85.714, position
[600,462.857]), V2 REACTIONS (empty name; one clip landed on track `"new"`), V3 VTuber Bottom
(crop top 54.955, scale 148, position [−740.2,854.4]), V4 VTuber Full on beats (scale 180,
position [−1017,624]), A1–A3 as 16:9.
Audio (both): dialogue `clip.audioGain` set +12 dB; `dynamics_rack` comp_on, threshold −24, ratio
2.2, makeup 6, lim_on, lim_threshold −1.5, output 1.5; BGM `volume.level` −21 with
`sequence.applyAudioTransition` `constant_power` 12 f in / 96 f out.

The user chose this Day 47 layout (game top, VTuber band below, full-screen VTuber on beats) over
the team's noted two-layer Short layout. Latest explicit user choice wins; ask if unsure.

## Subtitle history (what went wrong)

1. First Main export shipped with no caption track — user: "ไม่เห็น subtitle".
2. 44 Descript cues imported into both sequences: cues led speech by 2–4 s at the start, and the
   Short MP4 was truncated/unplayable (`..._sub_partial_after_app_timeout.mp4` in `_backup`).
3. V2: re-timed to word onsets → 60 short lines, Short margin 0.43, both re-exported; onset error
   0.01–0.02 s.
4. After the re-cut: 57 lines, numbers written as digits like Day 47 ("48 แล้วนะครับ",
   "2,490 คนแล้ว", "10K ซับ").

## Final numbers (both MP4s)

48.85 s, 60 fps, −14.1 LUFS, no black frames; true peak −0.3 dB (target ≤ −1) left as a warning.
Earlier rounds: Main 56.15 s −15.2 LUFS; V2 Main 56.1 s −15.1 / Short 58.3 s −14.0.

## Open items reported to the user

- Word timing used a local recogniser for onsets (text still Descript) — breaks the Descript-only
  rule; say so in the summary.
- No opening "Day N" title card (QC suggested one in the first 2 s); no full listen-through yet.
