---
name: filmcraft-overlay-cards
description: Use when adding overlay reference cards to FilmCraft.
version: 0.0.1
---

# FilmCraft Overlay Cards (16:9 & 9:16)

Place consistent, speech-synced overlay reference cards (การ์ดภาพประกอบ) onto FilmCraft `Main 16x9` and `Short 9x16` timelines via the live control bridge.

## When to use

- Adding illustration or reference cards over gameplay in `Main 16x9` and mirroring them into `Short 9x16`.
- Standardizing card design, frame size (~29% width), 8-frame cross-dissolves, and speech alignment across a multi-clip batch.

## Channel card standard

- **Design:** Dark navy card (`#0d1b2a`) with a thin cyan/violet border. Render every card in a batch to consistent pixel dimensions so apparent on-screen size stays uniform.
- **16:9 placement:** Center of frame (`position: [960, 540]`), scaled so card width is **~29% of frame width** (~557 px on 1920×1080). Center placement intentionally overlaps part of the scoreboard per channel reference.
- **9:16 placement:** Mirror into the paired `Short 9x16` sequence using the **exact same start/end timestamps** as `Main 16x9`, centered horizontally (`x = 540`) and scaled consistently without covering the `TH Subs` seam between the top pane and the VTuber face or the face (keep cards off the seam/face; see `filmcraft-project-export` §9:16 caption placement).
- **Transition:** Apply `cross_dissolve` (**8 frames**) on both card in and card out.
- **Timing & uniqueness:** Sync every card's in/out directly to the spoken cue (from audio/Descript timings, e.g. Shen 9.8–11.2 s). Do not reuse the same card image twice within the same clip unless intentionally repeated.

## Steps

1. Back up the `.fcproj` to `<job_dir>/_backup/` before modifying timelines.
2. Confirm the live app is open with `--control 9876` and the project loaded:
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-thai-subtitles/scripts/filmcraft_control.py" status
   ```
3. Confirm every card image lives inside `<job_dir>` (keep job assets in the footage folder) and check no clip assigns the same image path twice by mistake.
4. Import card PNGs into a dedicated bin (e.g. `Cards`) and place each card on an overlay video track above gameplay/VTuber at the exact speech-aligned start/end times using `--bridge 127.0.0.1:9876`:
   - `file.import` card paths into the `Cards` bin.
   - `sequence.open` the target `Main 16x9` sequence, `timeline.place` each card on a dedicated upper video track, set `motion.scale` / `motion.position` (`[960, 540]` for ~29% width in 16:9), and add 8-frame `cross_dissolve` transitions in/out.
5. Repeat placement on the paired `Short 9x16` sequence at the exact same timestamps, then save via `--bridge`:
   ```bash
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec file.save '{}' --bridge 127.0.0.1:9876 --compact
   ```

## Verify

```bash
"C:/Program Files/FilmCraft/filmcraft-cli.exe" inspect sequence --bridge 127.0.0.1:9876 --compact
"C:/Program Files/FilmCraft/filmcraft-cli.exe" render --seconds <card_mid> --out "<job_dir>/_qc/<clip>_card.png" --project "<p>.fcproj" --scale 0.5
```

Pass when:
- Both `Main 16x9` and `Short 9x16` sequences list every card on its overlay track at matching spoken timestamps with 8-frame `cross_dissolve` transitions;
- Rendered midpoint frames show uniform card width (~29% in 16:9), crisp dark navy fill with thin cyan/violet border, and clear separation from the `TH Subs` seam/face in `9:16`;
- No single clip contains unintentional duplicate card images.

## Pitfalls

- Guessing card timestamps from rough summaries desyncs the visual punchline from speech (e.g., Shen, hotel, Zed cues); always align to the spoken word.
- Running `--bridge` edits without a final `file.save` leaves changes only in memory; always save before rendering QC frames or exporting.
- Placing `.png`/`.jpg` cards on the same track as `rounded_crop` VTuber clips risks interfering with layout scripts; keep cards on a higher dedicated overlay track.
- After adding or retiming overlay cards, any existing MP4s in `export/` are stale and must be re-exported; keep their SRTs in `subtitle/` in step.
