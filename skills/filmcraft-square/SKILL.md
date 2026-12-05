---
name: filmcraft-square
description: Use when making 1:1 FilmCraft video or square boxes.
---

# FilmCraft Square (1:1)

Build a 1080×1080 square sequence headlessly with `filmcraft-cli.exe` (v0.21.0), reframe 16:9 footage into it (crop-fill or letterbox-fit), add square shape layers, and export a true 1080×1080 MP4. Create the `.fcproj` first with `filmcraft-project`.

## When to use

- "ทำคลิป square / 1:1 / 1080x1080" for an Instagram or Facebook feed.
- "สร้างกล่องสี่เหลี่ยม": a square box or frame graphic on any sequence.
- Converting a 16:9 cut to square without losing the subject.

## Steps

1. Read ids and the source size:
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" inspect project --project "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj" --compact
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" probe "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4"
   ```
2. Create the sequence and place the footage. Write `C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_square.jsonl` (`item` = the footage id; match `fps` to the source):
   ```jsonl
   {"id":"file.newSequence","params":{"name":"Square 1x1","width":1080,"height":1080,"fps":60}}
   {"id":"timeline.place","params":{"item":2,"track":"V1","seconds":0,"insert":false}}
   ```
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" run "C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_square.jsonl" --project "<p>.fcproj" --save --compact
   ```
   `timeline.place` returns `{"clips":[video,audio]}`. Use the first id in the next steps.
3. Reframe the footage by source size W×H:

   | Goal | Scale | 1920×1080 | 2560×1440 |
   |---|---|---|---|
   | Fill (crop the sides) | `1080/H*100` or `clip.fillFrame` | 100 | 75 |
   | Fit (bars top and bottom) | `1080/W*100` | 56.25 | 42.1875 |

   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec clip.fillFrame '{"clips":[<clip>]}' --project "<p>.fcproj" --save --compact
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<clip>,"effect":"motion","param":"scale","value":42.1875}' --project "<p>.fcproj" --save --compact
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec effects.setParam '{"clip":<clip>,"effect":"motion","param":"position","value":[740,540]}' --project "<p>.fcproj" --save --compact
   ```
   `position` is in sequence pixels, and `[540,540]` is the centre. A value of x>540 shifts the image right, so more of its left side shows. Use this to keep the avatar in frame.
4. Optional square shape. `size` must have equal sides. `position` is the shape's centre. `track` is 0-based, so `1` is Video 2, above the footage.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec graphics.newRectangle '{"position":[540,540],"size":[400,400],"seconds":4,"track":1}' --project "<p>.fcproj" --save --compact
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec graphics.set '{"clip":<shape>,"layer":0,"props":{"fill_color":"#ffcc00","stroke":true,"stroke_width":12,"opacity":80}}' --project "<p>.fcproj" --save --compact
   ```
   `graphics.newShape {"shape":"rectangle",...}` does the same job. Use `graphics.align {"clip":id,"align":"hcenter"|"vcenter"}` to centre the shape.
5. Export with the sequence's own size. Do not use a 16:9 preset.
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" export "C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/<job>_1x1.mp4" --format h264 --project "<p>.fcproj"
   ```
   Or use `file.exportMedia {"path":...,"format":"h264","width":1080,"height":1080,"loudnessLufs":-14,"wait":true}`.

## Verify

```bash
"/c/Program Files/FilmCraft/filmcraft-cli.exe" render --seconds 1 --out "C:/Users/pc-server/OpenBot/Shared/filmcraft/qc/<job>_1x1_1s.png" --project "<p>.fcproj" --scale 0.3
ffprobe -v error -show_entries stream=codec_name,width,height,sample_aspect_ratio,r_frame_rate -of compact "<out>.mp4"
```

The check passes when the video stream shows `width=1080|height=1080|sample_aspect_ratio=1:1` at the sequence fps and the frame shows the subject with no unintended bars. Use `graphics.list {"clip":id}` to read back the shape (`kind`, `quad`, `canvas`).

## Pitfalls

- v0.21.0 has **no square export preset**. `--preset "YouTube 1080p Full HD"` on a square sequence outputs **1920×1080** (verified). Use `--format h264` instead.
- A placed clip defaults to 100% scale, which is a centre crop at native pixels. A 2560×1440 source then looks zoomed in. Always set the scale.
- `clip.fillFrame` with no `clips` fails headlessly with "no clips selected".
- `exec` without `--save` writes nothing to disk.
- `graphics.set` and `sequence.open` print `null` when they succeed. Confirm with `graphics.list` or a rendered frame.
- A new rectangle is red with no stroke by default.
