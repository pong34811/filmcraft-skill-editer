# Batch close-out: Katy404 5-12-2026 (worked example)

The reference standard for a finished multi-clip batch: one `.fcproj`, 10 LoL clips, 20 timelines
(each clip in 16:9 and 9:16). Use it as the target state and the open-item checklist for the next batch.

## Project shape
- One file only: `Katy404_5-12-2026.fcproj` (job footage folder). 20 timelines = 10 clips × (16:9, 9:16).
- Clips: 01 Shen ไม่มีกันเวท · 02 กินเนื้อซอมบี้ · 03 ขายประกันเพื่อน (Arpiel) · 04 R ผิดคน ·
  05 ทีมจีนถามหมอดู · 06 ทีโม่ · 07 นกน้ำแข็ง · 08 วิลเลจเจอร์ · 09 ลิงสู้มอติไคเซอร์ · 10 ไม่น่าเกิดเป็น Zed.
- Team: claude lead + final QC · Hermes 16:9 + illustration cards · antigravity 9:16 ·
  chatgpt Thai subs from Descript · opencode project build, import, export.

## Thai subtitles (target state)
- Every timeline has exactly one caption track `TH Subs`: Mitr Bold 56, one line, ≤14 Thai chars.
- Bottom margin 0.19 (16:9) and 0.45 (9:16).
- Readback: ~682 cues per aspect, same count in both aspects, no errors.
- Fixes that recur with Descript on LoL footage:
  - Champion names come out as English look-alikes: "Chain" → "Shen" (clip 01). Check every champion/item name.
  - Mai yamok "ๆ" split to the start of the next cue (3 places, clips 04 and 08). Move it to the end of the
    previous cue; a cue must never start with "ๆ".
- Still open at close-out (report them; do not mark them confirmed):
  - 44 cues flagged for listening.
  - Unconfirmed names vs Descript: Timo, Devia, ท้องซา, Mortikaiser.
  - 138 cues shorter than 0.5 s (may flash). The split rule says min 0.5 s; count them, do not hide them.

## Illustration cards (16:9, Hermes)
- 28 cards across 10 timelines. Latest design: navy card with a thin cyan/violet border.
- As ordered by the user: centered, visible width ≈29% of the frame, every card about the same
  on-screen size (normalize from visible bounds, not a shared scale), 8-frame cross-dissolve in/out.
- Retimed to the spoken words: Shen 9.8–11.2 s; hotel card (03) and Zed (10) matched to speech.
- Centered cards partly cover the scoreboard. This follows the user's reference image; report it, do not move it.
- Check for repeated images in one clip: clip 05 used the same fortune-teller image twice (left open).

## 9:16 layout (antigravity)
- Two layers only: game on top (height 1056 px), VTuber full width bottom pane 1080×864. No blur background.
- Done on all 10 timelines. Saved as the standard in repo skill `filmcraft-square` (Mode B),
  script `skills/filmcraft-square/scripts/vertical_two_pane.py`, and channel memory.
- The same 28 cards go into 9:16 at the same times as 16:9.
- Known limit: the bottom pane still shows game pixels behind the avatar, because the VTuber is baked into
  the source capture. Only a separate VTuber source removes it; say so instead of adding a blur.

## Working method
- Edit live in the FilmCraft app through the control port (`--control 9876`, `--bridge 127.0.0.1:9876`) so
  the user sees each change.
- Back up before every edit: 20 backup sets in `_backup` by the end.
- Render a real frame after every change; parameter readback alone does not prove placement.

## Open items at close-out (the checklist pattern)
1. Stale exports: the 10 MP4s in `exports/16x9` were from the night of the 6th and missed that day's
   subtitle and card fixes → re-export all 10. An export older than the last project save is stale.
2. 9:16 not exported: `exports/9x16` empty.
3. Listen-check: 44 flagged cues + the unconfirmed names.
4. 138 cues < 0.5 s.
5. Clip 05 duplicate image.
6. 9:16 bottom pane shows game behind the avatar (source limit).
7. Uncommitted skills/scripts in `filmcraft-skill-editer` (commit only when the user asks).
