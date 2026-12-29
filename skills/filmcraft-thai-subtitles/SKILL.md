---
name: filmcraft-thai-subtitles
description: Use when making Thai subs for FilmCraft, SRT to captions.
version: 0.2.3
---

# FilmCraft Thai Subtitles

Take a Thai SRT (from Descript), split it into short one-line cues, lint it, import it as a caption track, style it with Mitr, and read it back.

> **ASR policy:** make the Thai transcript with the **Descript MCP first** (`import_media` for local files **or** `transcribe_audio_video` for a URL — choose one per recording, never both → `wait_for_job` → `export_transcript` SRT). If Descript cannot be used, switch at once to local GPU **two-engine `faster-whisper`** (`transcribe_two_engine.py`, rule 1 below) and tell the lead; use WhisperX on CPU only as the last resort if `faster-whisper` cannot run at all. Never stop the job to wait for the user, and do not use FilmCraft `sequence.transcribe`. Thai is not in Descript's language list, but auto-detect still transcribes it.

## Current channel style (both sequences)

For the shared one-project/two-sequence workflow:
- `Main 16x9` (1920×1080): Mitr Bold, **size 56**, margin `0.1706`, `lineSpacing` `2.0`.
- `Short 9x16` (1080×1920): Mitr Bold, **size 56**, bottom `0.4302`/outline 6/`lineSpacing` `2.0` for the standard 1056/864 layout (tested: text bottom ~37 px above the seam, above the face, not centered); for 608/1312 use top `0.2814`/size 46/outline 8/`lineSpacing` `2.0` (tested: centered on the seam); 0.683 bottom is clamped to 0.45.
- Use one line and at most **14 Thai characters per cue** in both sequences. These values supersede the legacy 16:9 `64` / margin `0.08` and 9:16 `72` / margin `0.22` defaults. Margins position text rather than change its size; verify them on a rendered frame and adjust for the composition if needed.

### References (`references/`)

- `filmcraft-srt-import.md`: import routes (headless or live app), facts about the control channel, and consent rules.
- `recon-brief-template.md`: brief for subagents that pick the final text per speech chunk from two ASR engines (rules + glossary).

## Long streams and batch highlights

Past batch work exposed three recurring subtitle failures: timings drift when cues are split by character count, segments can be duplicated across cuts, and unreviewed recognition can corrupt Thai or game names. Apply these rules (Descript first, Whisper fallback):

1. Work from the **locked edited dialogue audio**. Reuse an existing Descript transcript for that exact edit; otherwise transcribe with Descript MCP (`import_media` or `transcribe_audio_video`, then `wait_for_job` and `export_transcript`). If Descript cannot be used (tools missing, sign-in/quota failure, or calls fail after testing the `descript` server), tell the lead and switch at once to local GPU **two-engine `faster-whisper` via `uv`** (automatically loads `nvidia-cublas-cu12` / `nvidia-cudnn-cu12` DLLs via `gpu_env.py`, runs models sequentially to fit 4 GB VRAM, reduces `batch_size` and falls back to CPU with `WARNING` on OOM while preserving completed results, and keeps Engine A/B agreement check; Engine A defaults to `medium` if `TH_WHISPER_CT2` is unset — set `TH_WHISPER_CT2` to your converted `biodatlab/whisper-th-large-v3-combined` CT2 dir for the Thai fine-tune):
   `uv run --group asr python "$K/transcribe_two_engine.py" --dir "<subs>/subfix"`
   For first-time Thai model conversion, follow [Thai CT2 setup](references/thai-ct2-setup.md) outside the repo and set `TH_WHISPER_CT2`.
   Unchanged audio reuses cached text without loading a model. After re-cutting audio pass the clip ID or `--force`. See [ASR cache and compute type](references/asr-cache.md) for stale text, model changes or low VRAM.
   (Still a draft — always proofread numbers/names against audio, e.g. `1,000` vs `หนึ่งหมื่น`, `Creeper`.)
   Only if `faster-whisper` cannot run at all, use the WhisperX CPU last-resort fallback (`C:/Users/pc-server/tools/whisperx-venv/Scripts/whisperx.exe "<dialogue.wav>" --model large-v3 --language th --no_align --device cpu --compute_type int8 --chunk_size 6 --output_format srt --output_dir "<subs>/whisper_raw"`). Never stop and wait for the user. Do not use FilmCraft transcription.
2. Proofread the transcript (Descript or Whisper) against the edited audio, especially names, numbers, and words near cuts. Keep uncertain phrases flagged for a listen-through; do not invent text.
3. Split cues only at audible word/phrase boundaries, keeping each cue within the source cue's timing. Do not divide time by character share or reuse a cue across a cut. Timing/alignment tools may measure cue times, but must not generate or replace transcript text.
4. Run `caption_lint.py --max-chars 14 --min-seconds 0.5`; resolve all issues while preserving the transcript wording and audio timing. Deliver a listen list for any unresolved text uncertainty.
5. Import the single approved SRT into both existing sequences, verify track count/style and rendered frames, then export both sequences with burned captions and sidecar SRTs. A review export without captions is not delivery.

## When to use

- "ทำซับไทย" / "สร้าง subtitle ภาษาไทยแล้วใส่ FilmCraft" for a 16:9 or 9:16 clip.
- Importing an existing Thai `.srt` into a `.fcproj` caption track.
- Burning Thai captions into the export, or writing an SRT sidecar.

## Steps

Set these once per shell:

```bash
F="/c/Program Files/FilmCraft/filmcraft-cli.exe"
K=C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-thai-subtitles/scripts
W=C:/Users/pc-server/OpenBot/Shared/filmcraft/subs
P="<footage_dir>/<job>.fcproj"   # fall back to Shared/filmcraft/projects/<job>.fcproj if no footage folder
```

1. Get the Thai SRT from Descript and save it as `$W/<job>.srt`.
   - Find or create the project with `search_drive`, or `import_media` + `transcribe_audio_video`; wait with `wait_for_job`, then `export_transcript {"format":"srt"}`.
   - Keep the Descript project URL next to the SRT so the source stays traceable.
2. Split long cues into short one-line cues.
   - Keep each new cue inside its original cue's span. Use Descript word/phrase timings when available; if the SRT has only coarse segment times, align boundaries by listening against the source audio. Never split timing evenly or in proportion to text length, and never extend past the parent start/end.
   - For the current channel workflow, both 16:9 and 9:16: at most 14 Thai characters and about 1.5 s per cue where the speech allows.
   - Avoid cues shorter than 0.5 s: merge a tiny piece into its neighbour instead of flashing it (`caption_lint.py` enforces `--min-seconds 0.5` by default).
   - "Short" means one line per cue. Never meet the limit by wrapping a long cue onto two lines; that is not a split.
   - Never start a cue or line with `ๆ` (Mai Yamok) or a Thai combining/trailing mark; keep `ๆ` attached to the word before it.
   - Descript gives no word times. To get them, cut the audio at real pauses (`silencedetect` ~ -26 dB, 0.07 s; merge pieces under 0.2 s), join the pieces with 2 s of silence between them, and transcribe that file in Descript. Each piece then has known text and its own start/end. Where a cue must split inside one piece, cut at a deep energy dip (a stop consonant such as ก/ด/ต/ค/ป), not at a computed fraction.
   - After splitting, check that the joined cue text equals the Descript text with whitespace removed. Lint with `caption_lint.py --max-chars 14 --min-seconds 0.5` (it counts every code point, including tone and vowel marks).
3. Proofread the text against the audio, then run the lint, which must print `0 problem(s)`:
   ```bash
   uv run --no-sync python $K/caption_lint.py "$W/<job>.srt"
   ```
   Check game terms, champion names, numbers, and rude words that ASR often mangles (for example `Chain` vs `Shen`, `Timo` vs `Teemo`, `Mortikaiser` vs `Mordekaiser`, `Devia`). Flag any unconfirmed cue or proper noun for a listen-through against the source audio before burn-in export; ASR text is a draft until someone listens to it.
4. Import and style the captions in the visible window (default, so the user can watch): run the `launch` and `--live` commands under "Project open in FilmCraft" below. `launch` starts the app or switches the open window to this project; exit 2 prints what blocks it.
   - **Hidden run (only when the user does not need to watch and the project is not open):** import headlessly. Exit 3 means a track named `TH Subs` already exists: pass `--replace` to swap it.
     ```bash
     uv run --no-sync python $K/import_srt_filmcraft.py --project "$P" --srt "$W/<job>.srt" --format 16x9   # or 9x16
     ```
   - **Project open in FilmCraft:** do not write the file headlessly, because the app's next save overwrites it. If the app was opened without the control channel, ask the user to save and close it. Then import into the open window:
     ```bash
     uv run --no-sync python $K/filmcraft_control.py launch --project "$P"          # exit 2 = blocked, see message
     uv run --no-sync python $K/import_srt_filmcraft.py --live --srt "$W/<job>.srt" --format 16x9
     ```
     The track appears in the timeline right away, and the script runs `file.save`.
   - **Multi-sequence project (batch):** never create new sequences (`file.newSequence` / `file.newSequenceFromClip`) or re-import exported videos when adding subtitles. List existing `"type": "Sequence"` items and import each `.srt` directly into its sequence:
     ```bash
     "$F" inspect project --project "$P" --compact   # filter items where type == "Sequence"
     uv run --no-sync python $K/import_srt_filmcraft.py --project "$P" --sequence <seqId> --srt "$W/<clip>_th.srt" --format 16x9 --replace
     ```
     Move source `"type": "Movie"` items into a `Footage` bin (`file.newBin` + `file.moveToBin`) so the project root shows only the sequences (e.g. 12 sequences, not 24 mixed items).
5. Replacing subtitles: delete the old caption track, do not only disable it (`captions.deleteTrack {"track":id}`), so the old text can never burn in again. Back up the project first.
6. Optional: fix cues in place with `exec captions.setText '{"caption":id,"text":"..."}' --save` and `captions.delete '{"captions":[id]}' --save`. Then write the corrected SRT back:
   `exec captions.export '{"path":"<W>/<job>_th_final.srt","track":id}'`.
7. Export with burned-in captions, an SRT sidecar, or both:
   ```bash
   "$F" exec file.exportMedia '{"path":"C:/Users/pc-server/OpenBot/Shared/filmcraft/export/<job>.mp4","preset":"YouTube 1080p Full HD","burnCaptions":true,"captionSidecar":"srt","hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}},"wait":true}' --project "$P"
   ```

### Command reference

- `captions.import {"path","name","language":"th"}` returns `{"captions":n,"track":id,"sequence":id,"warnings":[]}`
- `captions.list` returns tracks with `id`, `label` (C1), `name`, `style`, and `captions[{id,in,out,text}]`
- Current channel style: `captions.setStyle {"track":id,"font":"Mitr","fontStyle":"Bold","size":56,"outline":6,"outlineColor":"#000000","background":false,"anchor":"bottom","margin":0.1706,"lineSpacing":2.0}` for `Main 16x9`; for `Short 9x16`, use the same settings with the tested placement from `filmcraft-project-export` §9:16 caption placement (1056/864 bottom `0.4302`/size 56/outline 6: text bottom ~37 px above the seam, above the face, not centered; 608/1312 top `0.2814`/size 46/outline 8: centered on the seam; 0.683 bottom is clamped to 0.45); do not use a fixed margin that lands on the face; if it overlaps, move the bottom crop down.
- `captions.deleteTrack {"track":id}`, `captions.setTimes`, `captions.trim`, `captions.move`
- `fonts.list` shows the installed family `Mitr`.

## Verify

```bash
"$F" exec captions.list --project "$P" --compact
"$F" render --seconds <cue mid> --out "C:/Users/pc-server/OpenBot/Shared/filmcraft/qc/<job>_sub.png" --project "$P" --scale 0.5
```

The check passes when:
- there is exactly one `TH Subs` track with `language th` and `style.font Mitr`;
- its caption count equals the SRT cue count;
- the rendered frame shows the Thai text fully inside the frame, not over the avatar's face/eyes or the game HUD (heart bar / hotbar in `Short 9x16`), with tone and vowel marks intact.

After a burn-in export, check one video frame of the output the same way.

## Pitfalls

- **Captions do not wrap automatically.** A long cue can run off the frame; split it instead of shrinking the font. The channel limit is 14 Thai characters per line in both formats.
- **`size` scales with frame height.** The current channel standard is Mitr Bold size `56` for 16:9 and 1056/864, and `46` for 608/1312. Do not use the retired `64` / `72` size defaults. Current style: `lineSpacing` `2.0` with `0.1706`/16:9; 1056/864 bottom `0.4302`/size 56/outline 6; 608/1312 top `0.2814`/size 46/outline 8; 0.683 bottom is clamped to 0.45; verify the rendered frame after changing them.
- **The default `lineSpacing` (1.25) cuts stacked Thai marks.** FilmCraft draws nothing above the line box, so "น้ำ", "ปั๊ม" and "ที่" lose the top of the tone mark. Keep `2.0`: 1.7 still clips 608/1312 and 1.8 has no spare pixel. A taller line moves the text, so when you change `lineSpacing` or `size`, lower the margin by about `(lineSpacing - 1.25) * size / 2160` from `0.19` / `0.45` / top `0.2974` and compare a rendered frame (the formula can be 1 px off). Projects styled before 0.2.2 keep the clipped style until their track is re-imported with `--replace`.
- **The 9:16 `0.45` is the maximum bottom margin FilmCraft accepts, not a centered seam position.** In `Short 9x16` stacked layouts, inspect a dense-HUD frame (e.g., heart/item bar at the bottom of the game band); test: 1056/864 bottom `0.4302`/size 56/outline 6 leaves the text bottom ~37 px above the seam and above the face, not centered; 608/1312 uses top `0.2814`/size 46/outline 8 and is centered on the seam; 0.683 bottom is clamped to 0.45 and unusable. If the caption overlaps the face, move the bottom crop down; do not change the margin to dodge the face.
- **Re-running `captions.import` adds a second track** with a new id instead of replacing the old one. Delete the old track first (`--replace` does this).
- **`captions.import` writes to the active sequence.** Open the correct sequence first.
- **Do not duplicate sequences when adding subtitles.** Adding captions with `captions.import` (or `import_srt_filmcraft.py --sequence <id>`) attaches a `C1` track directly to the existing sequence. Creating a new sequence or importing a burned-in export back into the project turns 12 sequences into 24 items.
- **`exec` without `--save` is not saved.** A later `render` or `export` reloads the file and will not show the edit.
- **`setText` and `setStyle` print `null` when they succeed.** Confirm with `captions.list`.
- **The live app needs a token on both sides.** `filmcraft.exe --control 9876` serves the port only when env `FILMCRAFT_CONTROL_TOKEN` (64 hex) is set. `filmcraft-cli --bridge 127.0.0.1:9876` must send the same token. `filmcraft_control.py` keeps the token in `%LOCALAPPDATA%\hermes\filmcraft-control-token`. Open the window with its `launch` command: the live scripts always send that file's token and ignore the Windows variable, which can be out of date. "FilmCraft refused the control token" means the window was opened with another token: save, close it and `launch` again. A double-clicked app has no control port, and v0.21.0 has no menu item for importing captions.
- **MCP live mode uses `FILMCRAFT_CONTROL_TOKEN` from the server's own environment.** If it is missing, set it with `filmcraft-mcp-setup` and restart the agent host.
- **Descript text is a draft.** It can mangle English champion/game names and numbers or drop words; flag uncertain terms and listen through before burn-in export.
- **Short cues (< 0.5 s) and leading `ๆ`:** Flashing sub-0.5 s cues or splitting `ๆ` onto a new cue/line hurts readability; `caption_lint.py` checks both automatically.
- **Cue timing from text length drifts.** Proportional splits were 1–2 s off on Katy404 Day 53. Once the cue text is final, measure the times on the exported audio with `katy404-series-workflow/scripts/align_cues_to_edit.py` (Thai wav2vec2 forced alignment), then replace the track. It measures timing only and is not a transcript source, so the text must still come from Descript or the Whisper fallback.
- **If Descript tools are missing or fail**, check `list_projects`, test the `descript` MCP server, and notify the lead in the same turn with the exact error, evidence, impact, and attempted fixes. If the server still cannot be used, switch to the approved Whisper fallback in rule 1 without waiting for the user; do not use any other ASR engine.
- **Never build cue times from the uncut source.** Transcribe and align the edited audio; a segment that crosses a cut must be split by real timing, never copied to both sides.
- **Proofread is not optional for batch jobs.** Shipping 46 clips with one unreviewed ASR pass produced the "ซับผิด/ไม่ตรงเสียง" complaint; deliver a listen list with every batch.
- **An open FilmCraft window keeps the version it loaded.** Saving a `.fcproj` from outside does not reload the app; close it without saving (or use Revert) and reopen before checking subtitles.
