---
name: filmcraft-render-video
description: Use when exporting FilmCraft sequences as MP4.
version: 0.0.6
---

# FilmCraft Video Render

Export an existing FilmCraft sequence to H.264 MP4 with optional burned-in captions, SRT sidecar, and loudness normalization. This skill renders only; it does not build or edit the project.

## When to use

- Render an approved FilmCraft sequence as a final MP4.
- Export both `Main 16x9` (1920×1080) and `Short 9x16` (1080×1920) from one project.
- Place verified exports in a requested delivery folder.

Do not use this skill to cut or revise a sequence; use `filmcraft-workflow-edit` first.

## Steps

1. Set absolute paths and place the project in the requested footage folder:
   ```bash
   F="C:/Program Files/FilmCraft/filmcraft-cli.exe"
   JOB="G:/My Drive/Projects/<channel>/<job>"
   P="$JOB/<job>.fcproj"
   SHARED_P="C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj"
   SCRATCH="C:/Users/pc-server/AppData/Local/hermes/cache/scratch"
   mkdir -p "$SCRATCH" "$JOB"
   ```
   Use `search_files` in `JOB` first. If exactly one `.fcproj` exists, reuse it. If none exists, check for the same job's project at `SHARED_P`; when present, copy it to `P` only after confirming `P` is absent, and keep using the `JOB` copy. Do not create a second project or render from `Shared` when a footage folder was given. If neither location has the project, stop and build it in `JOB` with `filmcraft-project`.
   Then inspect the project and confirm its sequences, source media, dimensions, and frame rates:
   ```bash
   "$F" inspect project --project "$P" --compact
   ```
   Use the sequence IDs returned by `inspect project`; do not assume fixed IDs. Stop if any required source is offline or unreadable. **Export freshness check:** only reuse an existing MP4 if its last-modified timestamp is newer than the latest `.fcproj` save and no subtitle, overlay-card, or layout edits occurred afterwards; treat older exports as stale and re-export.
2. Make one uniquely named temporary project copy per sequence. Open the target sequence only in that copy and save the active-sequence selection there; never save a render setup back to the source project, especially when it is open in FilmCraft. Set the numeric IDs to the values returned by `inspect project` (12 and 19 are only the Day 46 example):
   ```bash
   MAIN_ID=12
   SHORT_ID=19
   cp "$P" "$SCRATCH/<job>_<unique>_main_render.fcproj"
   cp "$P" "$SCRATCH/<job>_<unique>_short_render.fcproj"
   "$F" exec sequence.open item="$MAIN_ID" --project "$SCRATCH/<job>_<unique>_main_render.fcproj" --save --compact
   "$F" exec sequence.open item="$SHORT_ID" --project "$SCRATCH/<job>_<unique>_short_render.fcproj" --save --compact
   "$F" inspect sequence --project "$SCRATCH/<job>_<unique>_main_render.fcproj" --compact
   "$F" inspect sequence --project "$SCRATCH/<job>_<unique>_short_render.fcproj" --compact
   ```
   Confirm the readback is 1920×1080 for the horizontal copy and 1080×1920 for the vertical copy, at the intended frame rate.
3. Check that the destination filenames do not exist. Use `write_file` with the resolved absolute paths under `$JOB` to create `render_16x9.jsonl` and `render_9x16.jsonl`, each with one export command and a new output name. Always enable both `"hardwareEncoding":"auto"` and `"gpuRendering":"auto"` (preset defaults use software x264 / `gpuRendering: off`, much slower — measured 3 s 9:16 burned-caption NVENC: `gpuRendering` on **31.9 fps** vs off **7.9 fps**) and put loudness normalization inside `settings.effects.loudness` with `"true_peak_dbtp":-2.5` for AAC headroom (do not also pass `loudnessLufs`):
   ```jsonl
   {"id":"file.exportMedia","params":{"path":"G:/My Drive/Projects/<channel>/<job>/render_16x9.mp4","format":"h264","hardwareEncoding":"auto","burnCaptions":true,"captionSidecar":"srt","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}},"wait":true}}
   ```
   When exporting via the `export` subcommand directly, use the same `settings` structure:
   ```bash
   "$F" export "G:/My Drive/Projects/<channel>/<job>/render_16x9.mp4" --preset "YouTube 1080p Full HD" --gpu-rendering auto --settings '{"hardwareEncoding":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}' --project "$SCRATCH/<job>_<unique>_main_render.fcproj"
   ```
   Use `render_9x16.mp4` in the vertical JSONL. When captions are not wanted, set `burnCaptions` to `false` and omit `captionSidecar`. Run each export against its own copy, sequentially:
   ```bash
   "$F" --project "$SCRATCH/<job>_<unique>_main_render.fcproj" run "$JOB/render_16x9.jsonl" --compact
   "$F" --project "$SCRATCH/<job>_<unique>_short_render.fcproj" run "$JOB/render_9x16.jsonl" --compact
   ```
   Require `ok:true`, `"encoder"` confirming hardware/NVENC ran (not software), **`render_fps`** confirming GPU rendering actually engaged (`encoder: NVENC` alone can still run slowly at ~7.9 fps when `gpuRendering` is off), a non-zero frame count, an empty `offlineMedia` list, and no export warnings. Wait for the export command to finish completely before probing or running `check-render` on the output file. Do not start a second render if the first call times out; check the output file and process state first.
4. If a verified MP4 is already rendered elsewhere and only needs delivery, copy it without re-encoding. Compare SHA-256 hashes of source and destination, then probe the destination file.

## Verify

Run on each delivered MP4:

```bash
OUT="$JOB/render_16x9.mp4"  # Set to the exact file being checked; use render_9x16.mp4 for vertical.
MID=28                         # Choose a valid timestamp inside the clip.
QC="$SCRATCH/render_16x9_middle.png"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of compact "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null -
ffmpeg -hide_banner -nostats -i "$OUT" -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null -
ffmpeg -hide_banner -loglevel error -ss "$MID" -i "$OUT" -frames:v 1 -y "$QC"
```

Pass when the MP4 is H.264 with AAC audio, dimensions match the intended sequence, fps and frame count match the project, integrated loudness is approximately −14 LUFS with true peak below 0 dBFS, and no black segments are reported. Inspect a hook, middle, and tail frame for visible captions, correct framing, and no face/HUD obstruction. For a copied delivery file, source and destination SHA-256 hashes must match. Note: this exporter check does not replace independent final QC by the lead (`claude`) after the last edit or subtitle change.

## Automated Render Check (`check-render` pattern)

Beyond basic `ffprobe`/`ebur128`/`blackdetect`, **wait until the export finishes completely**, then check for frozen stretches, static intros, duplicate frames, and **inspect 1 frame per second** on the exported file (verified on `filmcraft-cli 0.21.1`):

```bash
OUT="$JOB/render_16x9.mp4"
FRAMES="$SCRATCH/check_frames"
mkdir -p "$FRAMES"
# 1. Exact duration, bitrate, resolution, fps, and audio stream presence
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,bit_rate -show_entries format=duration,size,bit_rate -of json "$OUT"
# 2. Frozen stretches and static intros (flags frames unchanged for >= 0.5 s)
ffmpeg -hide_banner -nostats -i "$OUT" -vf "freezedetect=n=-60dB:d=0.5" -an -f null -
# 3. Black gaps and hard cuts to black
ffmpeg -hide_banner -nostats -i "$OUT" -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null -
# 4. Extract 1 frame per second for visual inspection (captions, 2-layer 9:16 layout, no edge artifacts, clean ending)
ffmpeg -hide_banner -loglevel error -i "$OUT" -vf "fps=1" -y "$FRAMES/f_%03d.png"
# 5. FilmCraft timeline duplicate-frame report (must have the target sequence active; tracks start at V1; may include cross-aspect pairs)
"$F" exec sequence.duplicateFrames '{}' --project "$SCRATCH/<job>_<unique>_main_render.fcproj" --compact
```

Review the extracted 1-fps frames (`$FRAMES/f_*.png`) to confirm:
- captions are visible and readable throughout (not missing or clipped),
- `9:16` shows the full 2-layer layout across **every** clip (no full-screen accidental clips),
- no stray avatar/hair/shoulder artifacts appear at the pane edges, and
- the clip ends cleanly (not mid-sentence).

Treat a reported freeze at `0.00 s` as a static intro, mid-clip freezes as potential stalls/dropped frames, and black intervals as unexpected gaps or hard cuts to black. Note any intentional hold frame (e.g. end card or `clip.frameHold`) separately so QC does not confuse it with a defect.

_Adapted from `check-render` in [`kanishk-gangwar/filmcraft-mcp`](https://github.com/kanishk-gangwar/filmcraft-mcp) (MIT License); adapted for `filmcraft-cli` 0.21.1 while keeping `jhonsu01/filmcraft-mcp-server` as the MCP server._

## Pitfalls

- FilmCraft exports the active sequence only. Use a separate copy per aspect ratio and read back its dimensions before export.
- The FilmCraft app can later save its in-memory project over a headless change. Never save a temporary render setup to the original `.fcproj`.
- An export that lists `offlineMedia` can contain placeholder frames; stop and relink media before delivery.
- Set loudness explicitly in `settings.effects.loudness` (`target_lufs:-14`, `true_peak_dbtp:-2.5`) because not every preset normalizes audio; do not also pass `loudnessLufs`.
- Do not overwrite a previous final MP4. Choose a new filename or ask before replacing it.
- Never deliver or QC an MP4 whose timestamp predates the latest `.fcproj` edit (for example, after fixing subtitles or overlay cards in `Main 16x9` or `Short 9x16`); stale exports hide the latest changes.
- Use FFmpeg for analysis and still extraction only; avoid re-encoding an already-final H.264 export unless the user requests it.
- A local file under `G:/My Drive/` proves it exists in the mounted Drive folder; it does not by itself prove Google Drive has finished syncing it online.
