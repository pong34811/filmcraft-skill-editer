# Day 53 — build, black-bar fix, subtitle re-sync (worked example)

Job: `G:/My Drive/FilmCraft/Katy404/Minecraft/วันที่ 53 ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404`
Source: `2026-12-14 22-11-11.mp4`, 2560×1440, 60 fps, 80.5 s, talk-only intro (no game action to card).
Project: `katy404_day53.fcproj` (one project, `Main 16x9` = sequence item 12, `Short 9x16` = item 19).

## Timeline of the job (2026-12-14)

| Step | Who | What happened |
|---|---|---|
| Brief | user | "ตัดต่อคลิป … 2026-12-14 22-11-11.mp4" to @everyone |
| Subs (Descript) | chatgpt | Descript `import_media` refused: media-minute quota empty. Nothing written. |
| Build + export | opencode | `_work/make_day53.py` (from Day 52): local faster-whisper text, 16 segments, 80.5 → 63.3 s, 9 zoom beats, 65 cues, both MP4s into `exports/` |
| Main check | Hermes | read-only check of Main (did not re-save the project) |
| Final QC #1 | claude | found a 34 px black bar at the top of 16:9 full-game shots |
| Black-bar fix | opencode | V1 game clips scale 75 → 77.4375 (×1.0325), y 540 → 522.5, live via bridge, re-export 16:9 |
| Subtitle complaint | user | "subtitle แสดงไม่ตรงกับเสียง" (both formats) |
| Re-sync | claude | forced alignment on the exported audio, 65 → 61 cues, track replaced live in both sequences, both MP4s re-exported |
| Preview | claude | chat attachments are capped at 100 MB → 7 Mbps NVENC previews (~54 MB) |

## Edit (opencode, Day 52 pattern)

- Open on "สวัสดีทุกๆคน", drop the "1 2 3" count-in and pauses, end on "ขอบคุณนะครับ"; 16 segments.
- 16:9: full-screen game + VTuber Zoom beats (scale 120, pos [384, 216]); 9:16: game top / VTuber bottom
  (`game_box` [580,180,1840,1300], `avatar_cx` 2185, bottom 1.48, full 1.8) with full-screen VTuber on beats.
- Audio: dialogue +12 dB, compressor −24 dB / 2.2:1 / +6, limiter −1.5; BGM `bgm_cute_adventure_melody_island.wav`
  −21 dB, fades 12 f / 96 f; SFX pop −10 / whoosh −12 alternating on each beat.
- Captions Mitr Bold 56, outline 6, margin 0.19 (16:9) / 0.45 (9:16), ≤ 14 code points.

## Problem 1 — black bar (16:9 only)

- Measure: `ffmpeg -ss 3 -i out.mp4 -frames:v 3 -vf cropdetect=24:2:1 -f null -` → `1920:1046:0:34`.
  Source: `cropdetect` on the recording → `2560:1396:0:44` (44 px of black at the top, none at the bottom).
- Fix: scale every V1 game clip by 1080 ÷ 1046 = 1.0325 and move it up ~17.5 px. 9:16 is unaffected (its game crop already drops the top).
- Checking pitfall: `cropdetect=24:2:0` (reset 0) reports the union over the whole file, so one full frame hides
  a bar elsewhere. Check per frame (`reset=1`, a few frames at each time) at several full-game seconds.

## Problem 2 — subtitles off the voice (both formats)

Cause: `make_day53.py` set chunk times from an ASR pass and then split each chunk's cues **in proportion to
character count** (+0.25 s hold). Measured against the audio, 30 of 65 cue starts were off by > 0.25 s,
worst at 34–46 s (1–2 s late: the chunk times themselves were wrong there).

Second cause, found while aligning: the silence cuts removed real words. Re-transcribing the **export** audio
(faster-whisper large-v3 on the MP4, not the source) showed:
- ~28 s: "แต่พอ" sits in a cut gap (src 36.83–37.98) → not heard; "ไลฟ์สตรีม" is not spoken at all (both engines).
- ~34 s: "ยอดผู้ติดตามของเคที" sits in the gap src 45.07–46.78 → only "ตอนนี้อ่ะ … อยู่ที่ 2,579 คนแล้ว" is heard.

Fix (`scripts/align_cues_to_edit.py`, cue list `$JOB/_work/day53_cues_spoken.json`):
1. Extract the export audio, write the ordered list of everything audible as `[spoken form, cue text|null]`
   (numbers/English spelled as spoken, `ๆ` doubled, unsubtitled speech as `null`, cut words left out).
2. CTC forced alignment with `airesearch/wav2vec2-large-xlsr-53-th`; cue start = first phoneme − 0.03 s,
   end = last phoneme + 0.25 s, bridged to the next cue if the gap < 0.4 s, frame-snapped at 60 fps.
3. Cross-check: aligning the source audio and mapping through the plan segments gave the same starts
   (within ~0.05 s) for all cues outside the cut gaps.
4. Text changes, only where both engines agreed: drop "แต่พอ", "ไลฟ์สตรีมนั้น" + "จบแล้วก็มี" → "นั้นจบแล้วก็มี",
   drop "ยอดผู้ติดตาม", "ของเคทีอยู่ที่" → "อยู่ที่", merge the 0.1 s "ของ" into "ของเคทีอยู่ที่". 65 → 61 cues.
5. Live replace in both sequences: `import_srt_filmcraft.py --live --sequence 12 --format 16x9 --replace --no-save`,
   then `--sequence 19 --format 9x16 --replace` (saves). Read back: 61/61 cues, text and times equal to the SRT.
6. Export both to a local scratch folder (`file.exportMedia`, `burnCaptions`, `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}`, `captionSidecar srt`,
   ~4 min each), move old MP4/SRT to `_backup/subs_old_drift/`, copy up, compare byte sizes.

## Final numbers (measured by claude after the last change)

- 16:9: 1920×1080, 60 fps, 63.3 s, −14.1 LUFS, peak −1.4 dB, per-frame cropdetect full at 3 / 20 / 41.9 / 45 s.
- 9:16: 1080×1920, 60 fps, 63.32 s, −14.1 LUFS, peak −1.4 dB.
- Burned caption frames checked at 28.3 / 34.6 / 41.9 s.

## Open items

- ~34 s "ตอนนี้อ่ะ อยู่ที่ 2,579 คนแล้ว" sounds clipped; restoring "ยอดผู้ติดตามของเคที" means widening the
  cut src 45.07–46.78 (+~1.7 s), then re-timing beats/SFX and re-aligning captions. Offered, not requested yet.
- Text came from local ASR (Descript quota empty) — disclose; low-confidence cue: "Minecraft" (0.36).
- No title or illustration cards (talk-only intro).
