---
name: filmcraft-clip-covers
description: Use when making 16:9 and 9:16 covers for exported clips.
version: 0.1.1
---

# FilmCraft Clip Covers

One cover per clip per aspect ratio: **1920×1080** and **1080×1920** JPG, built from the channel's reference character, words that are really in the clip, and a real frame of that clip. Works for any channel; every path and channel choice lives in a job file. Talk to the user in Thai.

## When to use

- "ทำปกคลิป", "ทำ thumbnail แนวนอน/แนวตั้ง" for exported clips.
- Redoing covers: new background, new text, new pose.

## Steps

`<skill>` is this skill's folder and `<job>` the folder holding the clips; use absolute paths. Python needs Pillow with RAQM (`uv run --with pillow python ...`, or a Python that already has it), plus `ffmpeg`/`ffprobe` on PATH.

1. **Collect inputs.** For each clip: the exported 16:9 and 9:16 files, its transcript or subtitles, the character reference images (transparent PNG), and a bold font that covers the language (Thai default: Mitr Bold — check both `C:\Windows\Fonts\Mitr-Bold.ttf` and the per-user install `%LOCALAPPDATA%\Microsoft\Windows\Fonts\Mitr-Bold.ttf` (i.e. `C:\Users\<user>\AppData\Local\Microsoft\Windows\Fonts\Mitr-Bold.ttf` on this machine), since Mitr may be installed for the current user only). If the clip folder, clip files or reference images cannot be opened, ask. Do not guess content or substitute another character.
2. **Write the words from the clip.** One short hook (1–2 lines) and one secondary line, taken from what is said or shown. No claims, numbers or names the clip does not support; keep plans as plans ("will play", not "played"). Check Thai spelling, vowels and tone marks.
3. **Pick the character pose** whose expression and outfit match the clip. Use the reference images as they are.
4. **Pick a background frame** from the clip itself (no stock photos unless the user asks):
   ```bash
   python "<skill>/scripts/frame_sheet.py" "<job>/export/<clip>_16x9.mp4" "<tmp>/<clip>_frames.jpg"
   ```
   Choose a moment that matches the topic. Avoid frames with burned subtitles or pop-up cards; if the export has them, run the same command on the clean source footage. Choose the 16:9 and 9:16 crops separately, and crop out the on-stream character so it does not double the cover character.
5. **Privacy check, every frame, every crop.** Open the frame at full size and look for viewer names or chat messages, QR codes and barcodes, faces of real people, addresses, phone numbers, e-mail, account or order numbers, notifications and file paths. Crop them out; when a crop cannot, list boxes in `redact` (filled solid dark). Measure the box edges on the full-size frame, not on the small sheet. Then set `privacy_checked` to `true`. The script refuses to render without it.
6. **Cards (optional).** A supporting picture goes in `card`. Prefer a picture from the clip. Third-party pictures need a licence that allows the use, with the credit inside the card image; also list it for the video description. The script shrinks the card until neither the text nor the character touches it.
7. **Write the job file** (UTF-8; paths absolute or relative to this file):
   ```json
   {
     "font": "C:/Windows/Fonts/Mitr-Bold.ttf",
     "character": "refs/smile.png",
     "clips": [
       {
         "background": {"video": "footage/clip01.mp4", "time": 34.4},
         "hook": ["Line one", "Line two"],
         "sub": "Secondary line",
         "card": "cards/clip01.png",
         "16x9": {"clip": "export/clip01_16x9.mp4", "crop": [0, 0, 1380],
                  "redact": [[1300, 40, 600, 800]], "privacy_checked": true},
         "9x16": {"clip": "export/clip01_9x16.mp4", "crop": [760, 0, 607],
                  "privacy_checked": true}
       }
     ]
   }
   ```
   `crop` is `[x, y, width]` in source pixels; height follows the cover ratio (a 1920×1080 source allows 9:16 width up to 607.5, so use 607). A clip may override `character`. Optional per layout: `brightness` (default 0.58), `character_height`, `character_x`, `card_width`. Optional top level: `hook_color` (`#FF2626`), `sub_color` (`#FFFFFF`).
   That is the default `classic` style. For big tilted text plates, see [Label style](#label-style).
8. **Trial render** to a temporary folder, review, adjust:
   ```bash
   python "<skill>/scripts/make_covers.py" "<job>/covers.json" --out-dir "<tmp>/covers"
   ```
9. **Final render** without `--out-dir`: each cover is saved **beside its clip** as `<clip stem>_cover.jpg`. An existing file is never overwritten; the next free `_cover_v2.jpg`, `_cover_v3.jpg` is used. Attach the files too if the user asked, and report names, frame source and time, and card credits.

## Label style

Set `"style": "label"` at the top of the job, or on single clips. Without it nothing changes (`classic`). It draws one solid plate per line, tilted, with a hard offset shadow; a large character with an outline, cut by the bottom edge; and a bright, saturated background. The plates sit over the character, lower left in 16:9 and above the face in 9:16.

```json
{
  "font": "C:/Windows/Fonts/Mitr-Bold.ttf",
  "character": "refs/smile.png",
  "style": "label",
  "style_options": {
    "label_color": "#FFD600", "shadow_color": "#E91C2D", "text_color": "#120C18",
    "9x16": {"character_top": 825}
  },
  "clips": [
    {
      "background": {"video": "footage/clip01.mp4", "time": 34.4},
      "hook": ["Short line", "Punchline!"],
      "16x9": {"clip": "export/clip01_16x9.mp4", "crop": [0, 0, 1000],
               "privacy_checked": true},
      "9x16": {"clip": "export/clip01_9x16.mp4", "crop": [760, 0, 560],
               "character_x": 560, "privacy_checked": true}
    }
  ]
}
```

- **Text:** two short lines in `hook` work best; each line grows to the full plate width on its own, so the shorter line becomes the larger one. `sub` is optional and becomes one more plate. `hook_color` and `sub_color` are not used, and `card` is refused.
- **`style_options`** (all optional, for the whole job): `text_color`, `label_color`, `shadow_color`, `outline_color`, `angle` (3.5), `skew` (25), `shadow_offset` (`[22, 20]`), `outline` (15), `brightness` (1.1), `contrast` (1.05), `saturation` (1.4), `sharpen` (80), `bottom_shade` (0.55). A `"16x9"` or `"9x16"` block inside it sets any of these, or the layout values below, for one ratio.
- **Layout values**, also accepted in a clip's own `16x9` / `9x16`, which wins:

  | | 16x9 | 9x16 |
  |---|---|---|
  | `max_font` / `text_width` | 260 / 797 | 235 / 856 |
  | `label_x` | 30 (left edge) | 540 (centre) |
  | `label_bottom` (with shadow) | 1048 | 890 |
  | `character_height` / `character_top` | 1600 / 30 | 1675 / 825 |
  | `character_x` (centre) | 1455 | 540 |

- **Character size:** `character_height` is the height of the whole cut-out, including the part below the frame. References framed differently need their own value: compare **face size** across the set, not image height, and keep the plates clear of the eyes and mouth.
- **Background:** crop tight on the action (about 900–1100 px wide for 16:9, 500–600 for 9:16). In 16:9 only the upper left stays visible, in 9:16 only the top third.

## Hand-off to the uploader

Covers from this skill end in `_cover`, so `yt-upload` (in the uploader project) needs that ending. Upload only when the user asks, and run `dry-run` first:

```bash
uv run yt-upload dry-run --profile "<profile>" --folder "<clip folder>" --channel "<channel>" --thumbnail-suffix _cover
```

Use the same option with `upload`, including reruns. The ending must match the real files: `_cover_v2` after a second render. One run takes one ending, so if a folder mixes `_cover` and `_cover_v2`, upload each clip with `--file`. Portrait clips must be named `<name>_9x16`, which gives `<name>_9x16_cover.jpg`.

## Verify

- Every clip has both covers in the folder of its clip file, 1920×1080 and 1080×1920:
  `ffprobe -v error -show_entries stream=width,height -of csv=p=0 "<cover>.jpg"`
- Look at every cover at full size and small (320×180 / 180×320): text readable, Thai marks separate, face unobstructed, background recognisably from the clip and on topic.
- Zoom into the finished covers again for names, QR codes and personal data, including slivers at crop edges: the check is by eye, `privacy_checked` only records it and the script cannot detect anything.
- Card credit fully visible; character matches the reference.
- Older covers and source clips unchanged.
- After changing a script or an example job, run `python "<skill>/scripts/test_make_covers.py" "<font.ttf>"`; it must print `OK`.

## Pitfalls

- Thick black strokes can glue Thai upper marks to the tails of ป ฝ ฟ or the heads of ไ ใ โ; zoom in, and reword or change font if they merge.
- Many clips may share one slide as background. Crop into the part that matches each topic.
- A `redact` box is measured in source pixels and applies before the crop; each layout has its own list, so repeat it for both ratios when both show the area.
- The 9:16 cover is its own layout. Never crop the finished 16:9 cover into a portrait one.
- Do not commit clips, character images, job files with private paths, or covers to this repo.
