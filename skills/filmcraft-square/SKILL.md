---
name: filmcraft-square
description: Use when making 16:9 or 9:16 VTuber zoom or square boxes.
version: 0.3.2
---

# FilmCraft Square (16:9 & 9:16 VTuber Zoom)

Build **16:9** (`1920×1080`) or **9:16** (`1080×1920`) sequences with `filmcraft-cli.exe` (v0.21.0) via the live app control bridge (`--bridge 127.0.0.1:9876`)—or headlessly only when the app is closed—add Zoom Focus VTuber cuts or 2-layer vertical framing, add optional square box overlays, and export MP4s. Only `16:9` and `9:16` are used—do not create `1:1` or other aspect ratios. Create the `.fcproj` first with `filmcraft-project`.

## When to use

- "ทำคลิปแนวนอน 16:9 / แนวตั้ง 9:16" with VTuber zoom focus for YouTube or YouTube Shorts.
- "สร้างกล่องสี่เหลี่ยม": a square box or frame graphic on a `16:9` or `9:16` sequence.
- Adding dynamic `VTuber Zoom` / `VTuber Full` reaction cuts over gameplay (`katy404_day46` style).

## Steps

0. **Edit live in the open app, so the user can watch.** Do not edit the `.fcproj` headlessly while the user is waiting. Start the app with its control channel, open the project, and send every edit with `--bridge` (finish each script with `{"id":"file.save","params":{}}`):
   ```bash
   # FILMCRAFT_CONTROL_TOKEN (64 hex) must be the same for the app and the CLI; it is set in the user environment
   powershell -NoProfile -Command "Start-Process 'C:\Program Files\FilmCraft\filmcraft.exe' -ArgumentList '--control','9876'"
   # open.jsonl: {"id":"file.open","params":{"path":"<p>.fcproj"}}
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" run open.jsonl --bridge 127.0.0.1:9876 --compact
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" run <edits>.jsonl --bridge 127.0.0.1:9876 --compact
   ```
   If the app is already open without `--control` (port 9876 not listening), close it and start it again with `--control`. For the command examples below, replace `--project "<p>.fcproj" --save` with `--bridge 127.0.0.1:9876` (followed by `file.save`) whenever the live app is open; use headless `--project … --save` only for `inspect`, `render`, and `export` of a saved file, or when the app is closed.

1. Read project item ids and source dimensions:
   ```bash
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" inspect project --project "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj" --compact
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" probe "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4"
   ```
2. Create the sequence (`16:9` or `9:16` only) and place footage. Write `C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_seq.jsonl` (`item` = footage id; match `fps` to source):
   - **Horizontal `16:9` (`Main 16x9`, `1920×1080`):**
     ```jsonl
     {"id":"file.newSequence","params":{"name":"Main 16x9","width":1920,"height":1080,"fps":60}}
     {"id":"timeline.place","params":{"item":2,"track":"V1","seconds":0,"insert":false}}
     ```
   - **Vertical `9:16` (`Short 9x16`, `1080×1920`):**
     ```jsonl
     {"id":"file.newSequence","params":{"name":"Short 9x16","width":1080,"height":1920,"fps":60}}
     {"id":"timeline.place","params":{"item":2,"track":"V1","seconds":0,"insert":false}}
     ```
   ```bash
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" run "C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_seq.jsonl" --project "<p>.fcproj" --save --compact
   ```
   `timeline.place` returns `{"clips":[video,audio]}`. Use the video clip id below.
3. Frame gameplay and **Zoom Focus VTuber** cuts (example values for `2560×1440` source with bottom-right VTuber, as in `katy404_day46`):

   - **Mode A — Horizontal `16:9` (`1920×1080`):**
     - `V1` (`Gameplay`): full-frame game (`scale: 75.0`, `position: [960.0, 540.0]`; use `scale: 100.0` for `1920×1080` source).
     - `V2` (`VTuber Zoom` — top track, hook/punchline/reaction beats only):
       ```bash
       "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<vtuber_clip>,"effect":"motion","param":"scale","value":120.0}' --project "<p>.fcproj" --save --compact
       "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<vtuber_clip>,"effect":"motion","param":"position","value":[384.0,216.0]}' --project "<p>.fcproj" --save --compact
       ```

   - **Mode B (standard, user-approved) — two layers only: game top, VTuber bottom.** No blur fill, no third background layer. The panes touch at y=1056; no gap between layers.
     - Top pane `y 0–1056`: the game clip at `scale 97.7778`, `position [540, 528]` (a 1920×1080 source shows a center window ~1080 px wide; shift `position.x` per clip so the action stays in frame).
     - Bottom pane `y 1056–1920` (1080×864): the same source on its own track, `rounded_crop` to a source window with the pane aspect (1.25:1) around the baked-in avatar, `radius 0`, `motion.anchor` = window center, `scale = 1080 / windowWidth × 100`, `position [540, 1488]`. Katy404 (avatar bottom-right of 1920×1080): window `x 1270–1920, y 560–1080` → crop `left 66.146, top 51.852, right 0, bottom 0`, anchor `[1595, 820]`, scale `166.1538`.
     - Check the face/hair is below the seam; if the seam caption would overlap, lower the bottom crop; do not open a gap or stretch. Check a few frames per source (the avatar sways) before fixing the window.
     - Script: `uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-square/scripts/vertical_two_pane.py" plan|apply --seqs <ids> [--window x0,y0,x1,y1]` (live bridge; deletes any `gaussian_blur` fill clip, preserves `.png`/`.jpg` overlay card items, sets crop/motion, then run `exec file.save '{}' --bridge 127.0.0.1:9876`).
     - The avatar is baked into the game capture, so the bottom pane still shows game pixels behind it (e.g. minimap/HUD at the right edge). Only a separate VTuber source or a solid backdrop removes them; say so instead of adding a blur.
     - QC: render 2 frames per timeline from the saved project; the bottom pane must be avatar at full width with 0 black edge rows/columns.
   - **Mode B (older crop variant):**
     - `V1` (`Game Top`): `scale: 85.7143`, `position: [600.0, 462.8571]`, `crop: {left: 22.65625, right: 28.125, top: 12.5, bottom: 9.7222}`.
     - `V2` (`VTuber Bottom` — split-screen bottom): `scale: 148.0`, `position: [-740.2, 854.4]`, `crop.top: 54.955`.
     - `V3` (`VTuber Full` — top track, hook/punchline/reaction beats only, no crop):
       ```bash
       "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<vtuber_clip>,"effect":"motion","param":"scale","value":180.0}' --project "<p>.fcproj" --save --compact
       "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<vtuber_clip>,"effect":"motion","param":"position","value":[-1017.0,624.0]}' --project "<p>.fcproj" --save --compact
       ```

4. Optional square box graphic (`size` must have equal sides; `track` is 0-based, so `1` is Video 2):
   ```bash
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec graphics.newRectangle '{"position":[960,540],"size":[400,400],"seconds":4,"track":1}' --project "<p>.fcproj" --save --compact
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" exec graphics.set '{"clip":<shape>,"layer":0,"props":{"fill_color":"#ffcc00","stroke":true,"stroke_width":12,"opacity":80}}' --project "<p>.fcproj" --save --compact
   ```
   Use `[540,960]` for `9:16` center, or `graphics.align {"clip":id,"align":"hcenter"|"vcenter"}`.
5. Export with the matching YouTube preset:
   ```bash
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" export "C:/Users/pc-server/OpenBot/Shared/filmcraft/export/<job>_16x9.mp4" --preset "YouTube 1080p Full HD" --gpu-rendering auto --settings '{"hardwareEncoding":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}' --project "<p>.fcproj"
      "C:/Program Files/FilmCraft/filmcraft-cli.exe" export "C:/Users/pc-server/OpenBot/Shared/filmcraft/export/<job>_9x16.mp4" --preset "YouTube Shorts 1080×1920" --gpu-rendering auto --settings '{"hardwareEncoding":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}' --project "<p>.fcproj"
   ```

## Verify

```bash
"C:/Program Files/FilmCraft/filmcraft-cli.exe" render --seconds 1 --out "C:/Users/pc-server/OpenBot/Shared/filmcraft/qc/<job>_vtuber_1s.png" --project "<p>.fcproj" --scale 0.3
ffprobe -v error -show_entries stream=codec_name,width,height,sample_aspect_ratio,r_frame_rate -of compact "<out>.mp4"
```

The check passes when `ffprobe` shows `width=1920|height=1080` (`16:9`) or `width=1080|height=1920` (`9:16`) at `sample_aspect_ratio=1:1`, and rendered QC frames on both a `VTuber Zoom`/`VTuber Full` beat and a gameplay beat show the avatar centered and clear of the caption seam/face (`C1`). Use `graphics.list {"clip":id}` to read back any square shape (`kind`, `quad`, `canvas`).

## Pitfalls

- Only create `16:9` (`1920×1080`) and `9:16` (`1080×1920`) sequences—never `1:1` or other aspect ratios.
- A placed clip defaults to 100% scale; a `2560×1440` source looks zoomed in unless you set `scale: 75.0` for `16:9` gameplay.
- Place `VTuber Zoom` / `VTuber Full` only on hook, reaction, or punchline segments so it does not cover gameplay the entire video.
- `exec` without `--save` writes nothing to disk.
- `graphics.set` and `sequence.open` print `null` when they succeed; confirm with `graphics.list` or a rendered frame.
- A new rectangle is red with no stroke by default.
- **Punch-in without keyframes:** `timeline.razor {"time":ticks,"track":"V1"}` at the zoom start and end (razor on V1 leaves A1 whole), then on the middle clip set `motion.scale 150` and `position [480,270]`. That crops the bottom-right quadrant (where the Katy404 avatar sits) with no black edges. Ticks: 254016000000 per second.
- **Clip gain runs after clip effects.** A `hard_limiter` on a clip does not stop peaks that its `gainDb` adds. Put the limiter on the mix bus instead: `mixer.addInsert {"strip":"Mix","effect":"hard_limiter","postFader":true}`, then `mixer.setInsert {"strip":"Mix","slot":0,"params":{"max":-1.5}}`. Check the export with `ffmpeg -af ebur128=peak=true` (target about −14 LUFS, true peak ≤ −1 dBFS).
- **A copied `.fcproj` goes offline** when it sits in another folder (media paths are relative to the project). Test edits on a copy in the same folder, or expect `MEDIA NOT FOUND` in renders.
- 9:16 captions are on the seam between the top image and the bottom pane (above the face; if it overlaps, move the bottom crop down), not in a gap; keep zoom/card graphics out of the seam/face; never open a gap or stretch the image.
