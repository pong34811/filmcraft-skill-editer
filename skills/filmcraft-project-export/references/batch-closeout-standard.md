# Batch close-out standard (multi-clip FilmCraft job)

This is the target state for a finished batch: one `.fcproj`, N clips, 2×N timelines (16:9 + 9:16 per clip). Compare the project against it, then report every item in the checklist that is still open. The numbers come from a 10-clip Katy404 League of Legends batch, so treat them as a sense of scale, not as pass thresholds.

## Target state

### Project
- One `.fcproj` in the job footage folder, holding 2×N timelines named `NN <clip title>` and `NN <clip title> (9x16)`.
- Backups: one `_backup/` set per edit batch. Expect about 2 per clip over a full job.

### Thai subtitles (every timeline)
- Exactly one caption track `TH Subs`: Mitr Bold 56, one line, ≤14 Thai characters.
- Margin from the bottom edge: `lineSpacing` 2.0 (the default cuts stacked tone marks) with 0.1706 for 16:9; bottom 0.4302 for 1056/864 (text ~37 px above the seam, not centered); 608/1312 uses top 0.2814/size 46/outline 8 (centered); 0.683 is clamped to 0.45.
- Cue count per clip is the same in both aspects. For scale, 10 short LoL clips came to about 680 cues per aspect.
- Recurring Descript fixes on game footage:
  - Champion and item names come out as English look-alikes (`Chain` for Shen). Check every proper noun against the game.
  - Mai yamok `ๆ` lands at the start of the next cue. Move it to the end of the previous cue; no cue may start with `ๆ`.
- Always carry these forward as open items, never as "confirmed":
  - cues flagged for listening;
  - names Descript could not confirm (for example Timo/Teemo, Mortikaiser/Mordekaiser);
  - the count of cues shorter than 0.5 s, which can flash on screen.

### Illustration cards
- User's standard card: navy with a thin cyan/violet border.
- Placement: centered, visible width about 29% of the 16:9 frame, the same on-screen size on every card, 8-frame cross-dissolve in and out.
- Timing: starts on the spoken word, not on the SRT segment start, when the two differ.
- Centered cards can cover the scoreboard. This follows the user's reference image, so report the overlap rather than moving the card.
- The 9:16 twin carries the same cards at the same times.
- Flag any image used twice in one clip.

### 9:16 layout
- Two layers only:
  - game on top, 1080 wide and 1056 high;
  - VTuber at full width in the bottom pane, 1080×864;
  - no blur background (repo skill `filmcraft-square` Mode B, script `vertical_two_pane.py`).
- Source limit: when the avatar is baked into the game capture, the bottom pane still shows game pixels behind it. Report it; only a separate VTuber source removes it.

### Working method
- Edit live through the control port so the user sees each change.
- Back up before every edit.
- Render a real frame after every change; parameter readback alone does not prove placement.

## Open-item checklist (report every line that applies)

1. **Stale exports.** An MP4 older than the last project save misses the later subtitle and card fixes, so re-export it. `scripts/batch_closeout_check.py` marks it `STALE`, unless `filmcraft_export_all.py` has checked since that save that the sequence is unchanged ([rules](export-jobs.md)).
2. **Missing exports.** One aspect's export folder is empty or short of N files.
3. **Listen-check.** Flagged cues and unconfirmed names.
4. **Short cues.** The count of cues under 0.5 s.
5. **Duplicate images.** The same image used twice in one clip.
6. **Source limits.** For example, game visible behind a baked-in avatar.
7. **Skill repo.** Uncommitted skills or scripts. Commit only when the user asks.
8. **Final QC.** Who ran it, and whether it ran after the last change.
