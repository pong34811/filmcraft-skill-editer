---
name: filmcraft-square
description: Use when making 16:9 or 9:16 VTuber zoom or square boxes.
version: 0.2.0
---

# FilmCraft Square (16:9 & 9:16 VTuber Zoom)

Build **16:9** (`1920×1080`) or **9:16** (`1080×1920`) sequences headlessly with `filmcraft-cli.exe` (v0.21.0), add Zoom Focus VTuber cuts on punchline/hook beats, add optional square box overlays, and export MP4s. Only `16:9` and `9:16` are used—do not create `1:1` or other aspect ratios. Create the `.fcproj` first with `filmcraft-project`.

## When to use

- "ทำคลิปแนวนอน 16:9 / แนวตั้ง 9:16" with VTuber zoom focus for YouTube or YouTube Shorts.
- "สร้างกล่องสี่เหลี่ยม": a square box or frame graphic on a `16:9` or `9:16` sequence.
- Adding dynamic `VTuber Zoom` / `VTuber Full` reaction cuts over gameplay (`katy404_day46` style).

## Steps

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

   - **Mode B — Vertical `9:16` (`1080×1920`):**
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
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" export "C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/16x9/<job>_16x9.mp4" --preset "YouTube 1080p Full HD" --project "<p>.fcproj"
   "C:/Program Files/FilmCraft/filmcraft-cli.exe" export "C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/9x16/<job>_9x16.mp4" --preset "YouTube Shorts 1080x1920" --project "<p>.fcproj"
   ```

## Verify

```bash
"C:/Program Files/FilmCraft/filmcraft-cli.exe" render --seconds 1 --out "C:/Users/pc-server/OpenBot/Shared/filmcraft/qc/<job>_vtuber_1s.png" --project "<p>.fcproj" --scale 0.3
ffprobe -v error -show_entries stream=codec_name,width,height,sample_aspect_ratio,r_frame_rate -of compact "<out>.mp4"
```

The check passes when `ffprobe` shows `width=1920|height=1080` (`16:9`) or `width=1080|height=1920` (`9:16`) at `sample_aspect_ratio=1:1`, and rendered QC frames on both a `VTuber Zoom`/`VTuber Full` beat and a gameplay beat show the avatar centered and clear of bottom captions (`C1`). Use `graphics.list {"clip":id}` to read back any square shape (`kind`, `quad`, `canvas`).

## Pitfalls

- Only create `16:9` (`1920×1080`) and `9:16` (`1080×1920`) sequences—never `1:1` or other aspect ratios.
- A placed clip defaults to 100% scale; a `2560×1440` source looks zoomed in unless you set `scale: 75.0` for `16:9` gameplay.
- Place `VTuber Zoom` / `VTuber Full` only on hook, reaction, or punchline segments so it does not cover gameplay the entire video.
- `exec` without `--save` writes nothing to disk.
- `graphics.set` and `sequence.open` print `null` when they succeed; confirm with `graphics.list` or a rendered frame.
- A new rectangle is red with no stroke by default.
