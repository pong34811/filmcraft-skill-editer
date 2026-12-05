---
name: filmcraft-thai-subtitles
description: Use when making Thai subs for FilmCraft, SRT to captions.
---

# FilmCraft Thai Subtitles

Turn a FilmCraft sequence's own audio into a Thai SRT with local ASR, lint the SRT, import it as a caption track, style it with Mitr, and read it back. **Use WhisperX** (large-v3 with the Thai wav2vec2 character alignment and `whisperx_short_srt.py`). A gap-test benchmark showed this keeps cues closest to the voice: median onset error 0.08 s, against 0.27–1.10 s for faster-whisper words and for whisper-skill. The faster-whisper `asr_words_th.py` path is only a fallback while WhisperX cannot run; say so when you fall back. ASR text is a draft until someone listens to it. FilmCraft's `sequence.transcribe` is not used because it offers only `en|auto`.

Cue length depends on the format. For 16:9, use the channel's 36-glyph limit. For 9:16, and for any short clip, use at most 14 Thai characters per cue.

### References (`references/`)

- `filmcraft-srt-import.md`: import routes (headless or live app), facts about the control channel, and consent rules.
- `short-clip-cues.md`: the WhisperX command, the knobs of `whisperx_short_srt.py`, and measured results.
- `asr-sync-benchmark.md`: the gap-test method and the results that compare WhisperX, faster-whisper, and whisper-skill.
- `asr-sync-comparison.md`: how to run the gap test step by step when a new ASR tool needs comparing.
- `whisperx-timing.md`: mapping audio to sequence time, choosing the timestamp mode, and validating before import.

## When to use

- "ทำซับไทย" / "สร้าง subtitle ภาษาไทยแล้วใส่ FilmCraft" for a 16:9 or 9:16 clip.
- Importing an existing Thai `.srt` into a `.fcproj` caption track.
- Burning Thai captions into the export, or writing an SRT sidecar.

## Steps

Set these once per shell:

```bash
F="/c/Program Files/FilmCraft/filmcraft-cli.exe"
K=C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/filmcraft-thai-subtitles/scripts
V=C:/Users/pc-server/Desktop/agent-edite-davinci_resolve/.venv/Scripts/python.exe   # faster_whisper + CUDA + pythainlp
W=C:/Users/pc-server/OpenBot/Shared/filmcraft/subs
P="C:/Users/pc-server/OpenBot/Shared/filmcraft/projects/<job>_16x9.fcproj"
```

1. Export the audio in sequence time. Transcribe the cut, not the raw source, so the SRT times already match the timeline.
   ```bash
   "$F" exec sequence.open item=<seqId> --project "$P" --save
   "$F" export "$W/<job>.wav" --format wav --project "$P"
   ffmpeg -v error -y -i "$W/<job>.wav" -ac 1 -ar 16000 "$W/<job>16k.wav"
   ```
2. Run ASR. A 25 s clip takes about 36 s on the GTX 1650, including model load. Add `--no-vad` if quiet speech under music gets dropped. Any segment with `lp` around -1.2 or lower over a long span is a hallucination: run ASR again on that window.
   ```bash
   $V $K/asr_words_th.py "$W/<job>16k.wav" "$W/<job>_asr.json"
   ```
3. Build the cues. The builder uses the house style: at most 14 Thai characters and 1.5 s per cue, 2-frame gaps, frame-snapped. Suspect segments are listed in the report and are never dropped silently.
   ```bash
   N=$("$F" inspect sequence --project "$P" --compact | python -c "import sys,json;print(json.load(sys.stdin)['durationFrames'])")
   python $K/words_to_short_srt.py "$W/<job>_asr.json" "$W/<job>_th.srt" --fps 60 --end-frame $N --report "$W/<job>_th.report.json"
   ```
   **Short clips, or when the subtitles are too long:** build short cues from WhisperX character alignment, so the text changes with the voice.
   ```bash
   X=C:/Users/pc-server/tools/whisperx-venv/Scripts
   $X/whisperx.exe "$W/<job>16k.wav" --model large-v3 --language th --device cuda --compute_type float16 --batch_size 4 --chunk_size 10 --vad_onset 0.3 --vad_offset 0.25 --align_model airesearch/wav2vec2-large-xlsr-53-th --return_char_alignments --output_format json --output_dir "$W/wx"
   $V $K/whisperx_short_srt.py "$W/wx/<job>16k.json" "$W/<job>_th_short.srt" "$W/<job>_short.report.json" --end-frame $N --term Wukong --fix "หงุดหยิด=หงุดหงิด"
   $V $K/verify_srt_sync.py "$W/<job>_th_short.srt" "$W/<job>16k.wav"      # exit 1 = cue over silence or > 0.4 s off
   ```
   Each cue has at most 14 characters and lasts at most 1.8 s. A new cue starts at every pause of 0.25 s or more. Thai words are never cut in half. On the Katy404 test clip, the 35 long cues became 98 short ones. Cue starts matched faster-whisper word times with a median difference of 0.07 s.
4. Proofread the SRT text and keep the cue times. Check names (for example, ASR heard เคที as เทที่), check every number by ear, and remove countdown leftovers such as "1 2 3". Then run the lint, which must print `0 problem(s)`:
   ```bash
   python $K/caption_lint.py "$W/<job>_th.srt"
   ```
5. Import and style the captions. First check whether FilmCraft has the project open:
   ```bash
   python $K/filmcraft_control.py status
   ```
   - **Project not open:** import headlessly. Exit 3 means a track named `TH Subs` already exists: pass `--replace` to swap it.
     ```bash
     python $K/import_srt_filmcraft.py --project "$P" --srt "$W/<job>_th.srt" --format 16x9   # or 9x16
     ```
   - **Project open in FilmCraft:** do not write the file headlessly, because the app's next save overwrites it. Ask the user to save and close FilmCraft. Then relaunch it with the authenticated control channel and import into the open window:
     ```bash
     python $K/filmcraft_control.py launch --project "$P"          # exit 2 = project still open elsewhere
     python $K/import_srt_filmcraft.py --live --srt "$W/<job>_th.srt" --format 16x9
     ```
     The track appears in the timeline right away, and the script runs `file.save`.
   - **Multi-sequence project (batch):** never create new sequences (`file.newSequence` / `file.newSequenceFromClip`) or re-import exported videos when adding subtitles. List existing `"type": "Sequence"` items and import each `.srt` directly into its sequence:
     ```bash
     "$F" inspect project --project "$P" --compact   # filter items where type == "Sequence"
     python $K/import_srt_filmcraft.py --project "$P" --sequence <seqId> --srt "$W/<clip>_th.srt" --format 16x9 --replace
     ```
     Move source `"type": "Movie"` items into a `Footage` bin (`file.newBin` + `file.moveToBin`) so the project root shows only the sequences (e.g., 12 sequences, not 24 mixed items).
6. Optional: fix cues in place with `exec captions.setText '{"caption":id,"text":"..."}' --save` and `captions.delete '{"captions":[id]}' --save`. Then write the corrected SRT back:
   `exec captions.export '{"path":"<W>/<job>_th_final.srt","track":id}'`.
7. Export with burned-in captions, an SRT sidecar, or both:
   ```bash
   "$F" exec file.exportMedia '{"path":"C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/16x9/<job>.mp4","preset":"YouTube 1080p Full HD","burnCaptions":true,"captionSidecar":"srt","wait":true}' --project "$P"
   ```

### Command reference

- `captions.import {"path","name","language":"th"}` returns `{"captions":n,"track":id,"sequence":id,"warnings":[]}`
- `captions.list` returns tracks with `id`, `label` (C1), `name`, `style`, and `captions[{id,in,out,text}]`
- `captions.setStyle {"track":id,"font":"Mitr","fontStyle":"Bold","size":64,"outline":6,"outlineColor":"#000000","background":false,"anchor":"bottom","margin":0.08}`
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
- the rendered frame shows the Thai text fully inside the frame, not over the face or eyes, with tone and vowel marks intact.

After a burn-in export, check one video frame of the output the same way.

## Pitfalls

- **Captions do not wrap automatically.** A long cue runs off both edges. On 9:16 at size 72, a 14-character cue fits (about 72% of the width), but 27 characters clip even at size 56. Split long cues instead of shrinking the font.
- **`size` scales with frame height.** These defaults were checked visually: 16:9 uses `64` with margin `0.08`, and 9:16 uses `72` with margin `0.22`.
- **Re-running `captions.import` adds a second track** with a new id instead of replacing the old one. Delete the old track first (`--replace` does this).
- **`captions.import` writes to the active sequence.** Open the correct sequence first.
- **Do not duplicate sequences when adding subtitles.** Adding captions with `captions.import` (or `import_srt_filmcraft.py --sequence <id>`) attaches a `C1` track directly to the existing sequence. Creating a new sequence or importing a burned-in export back into the project turns 12 sequences into 24 items.
- **`exec` without `--save` is not saved.** A later `render` or `export` reloads the file and will not show the edit.
- **`setText` and `setStyle` print `null` when they succeed.** Confirm with `captions.list`.
- **ASR needs 16 kHz mono 16-bit WAV.** FilmCraft exports WAV at 48 kHz stereo, so always downmix with ffmpeg.
- **WhisperX 3.8.6 is installed** in `C:\Users\pc-server\tools\whisperx-venv` with CUDA torch (`2.8.0+cu128`, `cuda True` on the GTX 1650). See the `whisperx-thai-subs` skill.
- **ASR makes up names and can drop digits in numbers.** Never deliver ASR text that nobody has listened to.
- **The live app needs a token on both sides.** `filmcraft.exe --control 9876` serves the port only when env `FILMCRAFT_CONTROL_TOKEN` (64 hex) is set. `filmcraft-cli --bridge 127.0.0.1:9876` must send the same token. `filmcraft_control.py` keeps the token in `%LOCALAPPDATA%\hermes\filmcraft-control-token`. A double-clicked app has no control port, and v0.21.0 has no menu item for importing captions.
- **`filmcraft-mcp-server` v1.1.6 live mode sets no token**, so `run_commands live=true` cannot connect to FilmCraft 0.21.0. Use the scripts here instead.
- **Build short cues only from word or character timing.** Splitting segment times (WhisperX `--no_align`) makes the text drift away from the voice.
- **Use the `deepcut` tokenizer, not `newmm`.** `newmm` leaves chunks of 20 or more characters that cannot fit in 14. Pass custom words as `pythainlp.util.Trie`.
- **Use energy checks only as a basic safety check.** Game audio never goes quiet, so `verify_srt_sync.py` passed every pipeline and cannot tell which is better. To compare pipelines, use the gap test: `make_gap_test.py` builds a test file with silences at known times, and `score_gap_test.py` scores each SRT against it.
- **Do not use whisper-skill (github.com/215meng/whisper-skill) for subtitles.** It writes one cue per segment (3–7 s, up to 76 characters). On the gap test, its median onset error was 1.10 s and a cue stayed on screen through all 11 silences. WhisperX with character alignment had a median onset error of 0.08 s, and a cue stayed on screen through 2 of the 11 silences.
- **Fast speech leaves a few very short cues.** About 11 of 98 cues stay under 0.5 s, because merging them would break the 14-character limit.
