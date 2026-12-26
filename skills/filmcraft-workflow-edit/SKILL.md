---
name: filmcraft-workflow-edit
description: Use when editing 16:9/9:16 clips, add hooks and zooms.
version: 0.2.2
---

# FilmCraft Workflow Edit (16:9 + 9:16)

Build a retention-focused horizontal (1920×1080) or vertical (1080×1920) sequence in the visible FilmCraft window, so the user can watch: tight cuts from a cut list, punch-in zooms, transitions on scene changes, a Thai hook title that pops in, BGM ducking, and the vertical "game on top / avatar below" stack. Create the `.fcproj` first with `filmcraft-project`; make subtitles with `filmcraft-thai-subtitles` (Descript first, Whisper fallback). Scripts are Python stdlib only.

## When to use

- "ตัดคลิปแนวนอน/แนวตั้งให้น่าสนใจ", "ทำ Shorts จากไลฟ์", "ใส่ซูม ใส่ฮุค ใส่ทรานซิชัน".
- hermes (16:9) or Antigavity (9:16) building a sequence from the lead's cut list.
- Turning a 16:9 gameplay + avatar recording into a 9:16 stacked layout.

## Files

| File | Job |
|---|---|
| `scripts/fc_cutplan.py` | Plan JSON → new sequence: place segments, layout, punch-ins, transitions, hook. Opens the project in the FilmCraft window and edits there (`--headless` = hidden). Exit 0 ok, 1 CLI fail, 2 bad plan or window blocked (message says why), 3 sequence name exists. Writes `<plan>_<seq>_1_place.jsonl`, `_2_polish.jsonl`, `_3_hook.jsonl` as the edit record. |
| `scripts/fc_timeline.py` | One row per clip: track, frames, source in, speed, keyframed params, transitions. |
| `scripts/plan-16x9.json` | Template, layout `full`. |
| `scripts/plan-9x16-stack.json` | Template, layout `stack`. |

Plan keys: `layout` = `full` (fit width), `fill` (crop to fill; `fill_focus_x` or per-segment `focus_x`, source px), `stack` (blurred fill bg + game band + rounded avatar crop; `stack.game_y`, `avatar_crop` % left/top/right/bottom, `avatar_scale`, `avatar_y`, `blur`). Segment keys: `in`, `out` (source seconds), `punch` (e.g. 1.15), `focus` [x,y] source px, `punch_seconds` (0.25), `transition`, `transition_frames` (12). `hook`: `text`, `seconds`, `y`, `size`, `font`, `color`.

## Steps

1. Back up, then read state (headless `edit.undo` does not survive between CLI calls, so the backup is the only undo):
   ```bash
   cp "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj" "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/backup/<job>_before_edit_$(date +%H%M%S).fcproj"
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-workflow-edit/scripts/fc_timeline.py" "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj"
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" inspect project --project "C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>.fcproj" --compact
   ```
2. Build the cut list (source seconds). Map dead air:
   ```bash
   ffmpeg -i "C:/Users/pc-server/OpenBot/Shared/filmcraft/input/<source>.mp4" -af silencedetect=n=-35dB:d=0.5 -f null - 2>&1 | grep silence_
   ```
   Drop menus, countdowns, silences > 0.5 s, repeated attempts. Open cold on the strongest line or reaction (hook in the first 1–3 s), keep segments 2–8 s, end on the payoff or CTA. 16:9 ≈ 45–90 s; 9:16 ≤ 60 s with one idea.
3. Mark beats: `punch` 1.1–1.2 with `focus` on the face or the game action at each joke, reaction, or reveal; about one visual change every 3–5 s. Put a `transition` only on scene changes (`whip`, `cross_zoom`, `flash`); use hard cuts elsewhere.
4. Copy a template to `C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_plan16.json`, fill it in, then run (dry run first, new sequence name each run):
   ```bash
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-workflow-edit/scripts/fc_cutplan.py" "C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_plan16.json" --dry-run
   uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-workflow-edit/scripts/fc_cutplan.py" "C:/Users/pc-server/OpenBot/Shared/filmcraft/scripts/<job>_plan16.json"
   ```
5. Audio: write `<job>_audio.jsonl`, end it with `{"id":"file.save","params":{}}`, and `run` it with `--bridge 127.0.0.1:9876` (window opened in step 4):
   ```jsonl
   {"id":"timeline.place","params":{"item":<bgm>,"track":"A2","seconds":0,"insert":false,"video":false}}
   {"id":"essentialSound.setType","params":{"clips":[<dialogue clips>],"type":"dialogue"}}
   {"id":"essentialSound.setType","params":{"clips":[<bgm clip>],"type":"music"}}
   {"id":"essentialSound.set","params":{"clips":[<bgm clip>],"key":"ducking.reduceDb","value":-12}}
   {"id":"essentialSound.generateDucking","params":{"clips":[<bgm clip>]}}
   {"id":"clip.audioGain","params":{"clips":[<bgm clip>],"mode":"set","db":-8}}
   ```
6. Subtitles with `filmcraft-thai-subtitles`. Vertical cues stay short, on the seam between the top image and the bottom pane (above the face; if it overlaps, move the bottom crop down), and out of the Shorts UI zone (bottom ~20 %, right edge).
7. Export to a new file:
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec file.exportMedia '{"path":"C:/Users/pc-server/OpenBot/Shared/filmcraft/export/<job>_16x9.mp4","preset":"YouTube 1080p Full HD","hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}},"wait":true}' --project "<p>.fcproj" --compact
   ```
   For 9:16 use preset `"YouTube Shorts 1080×1920"` and `export/`; write the SRT to `subtitle/`.

Useful extras: `effects.list '{"kind":"VideoTransition"}'` / `'{"kind":"Video"}'` (real ids), `effects.apply` (`camera_shake`, `vignette`, `rgb_split`, `drop_shadow`), `clip.speedDuration`, `lumetri.applyPreset`, `markers.add`.

## Shot Selection (`select-shots` pattern)

Before finalizing the cut list, score raw candidate clips and pick the cleanest in/out window per clip using `filmcraft-cli` (0.21.1) and FFmpeg:

1. **Open the target sequence first** (`sequence.open {"item": <seq_id>}`), then probe clip metadata and detect scene boundaries (verified on `filmcraft-cli 0.21.1`). Pass the placed `clip` id from `inspect sequence` and **at least one action flag** (`applyCuts`, `createSubclips`, or `generateMarkers`):
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" probe "<source>.mp4"
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec clip.sceneEditDetection '{"clips":[<clip_id>],"sensitivity":50,"minShotFrames":6,"applyCuts":false,"generateMarkers":true,"wait":true}' --bridge 127.0.0.1:9876 --compact
   ```
   (Use `"applyCuts":false` first so you inspect proposed boundaries without splitting clips prematurely. Verified on `filmcraft-cli 0.21.1`: returns exact cut ticks in `result.clips[0].cuts` / `mediaCuts` — 254016000000 ticks/s — while headless `inspect sequence` showed `markers: []`.)
2. Render midpoint thumbnails (or extract a contact sheet) to review **sharpness, camera shake, exposure, and color balance**. For portrait/vertical review sheets of wide shots, crop a landscape slice around the main subject so framing stays legible.
3. Choose the strongest steady window per shot (avoid motion-blurred tails, exposure pops, and dead-air heads) before writing `plan16.json` for `fc_cutplan.py`.
4. To check for duplicate frames on a sequence (`sequence.duplicateFrames`), make sure the **target sequence is active**, remember video tracks are **`V1`-based** (not `V0`), and note results may include **cross-aspect duplicate pairs** (e.g. matching source frames across 16:9 and 9:16 sequences).

_Adapted from `select-shots` in [`kanishk-gangwar/filmcraft-mcp`](https://github.com/kanishk-gangwar/filmcraft-mcp) (MIT License); adapted for `filmcraft-cli` 0.21.1 while keeping `jhonsu01/filmcraft-mcp-server` as the MCP server._

## Verify

```bash
uv run --no-sync python "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-workflow-edit/scripts/fc_timeline.py" "<p>.fcproj"
"/c/Program Files/FilmCraft/filmcraft-cli.exe" render --seconds <beat> --out "C:/Users/pc-server/OpenBot/Shared/filmcraft/qc/<job>_<beat>.png" --project "<p>.fcproj" --scale 0.25
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of compact "<out>.mp4"
ffmpeg -nostats -i "<out>.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -A3 "Integrated"
```

Render the hook, each punch (+0.4 s), each transition midpoint, and the tail. Pass when the timeline shows the planned segments with keyframed `motion.scale` on punch clips, no frame has a black edge, the export is 1920×1080 or 1080×1920 at the sequence fps, and `I:` ≈ −14 LUFS.

## Pitfalls

- `timeline.razor` with `"track":"V1"` cuts video only; audio stays one clip and ripple deletes desync. Omit `track`, or build from the cut list with `sourceIn`/`duration` as `fc_cutplan.py` does.
- `timeline.trim` (`{"clip":id,"edge":"in|out","mode":"regular|ripple","delta":ticks|"deltaFrames":i64,"linked":bool?}`): the default `linked` behavior can ripple/trim linked clips too far (leaving 1-frame stubs in real edits). Pass `"linked": false` explicitly when trimming a single clip, or prefer export `--range custom --start <s> --end <e>` for short clips.
- Keyframe scale and position together. A position keyframe with no matching scale left a black bar; `fc_cutplan.py` clamps position so the image covers the frame.
- Point text is not centred until `graphics.set` sets `"align":"center"`.
- In `stack`, a big `punch` pushes the avatar panel over the game band and off the sides. Keep stack punches ≤ 1.07 or lower `avatar_scale`.
- `avatar_crop`, `game_y`, `avatar_y`, and focus points are per recording. Measure them on a rendered frame for each job.
- "YouTube 1080p Full HD" does not normalise loudness, and both presets ship with GPU rendering off. Pass `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}` to every `file.exportMedia`, then measure I/TP on the delivered file.
- Software export runs ~9.5 fps at 1080p60 (14 s took 88 s). Budget ~6 min per minute of output.
- Do not edit headlessly (`--headless`, `--project ... --save`) while the project is open in the app; its next save overwrites those edits. Go through the window.
- `exec` without `--save` writes nothing. `sequence.open` and `graphics.set` print `null` on success; read back with `fc_timeline.py`.
