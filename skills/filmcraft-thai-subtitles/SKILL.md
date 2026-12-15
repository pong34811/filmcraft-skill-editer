---
name: filmcraft-thai-subtitles
description: Use when making Thai subs for FilmCraft, SRT to captions.
version: 0.1.0
---

# FilmCraft Thai Subtitles

Take a Thai SRT (from Descript), split it into short one-line cues, lint it, import it as a caption track, style it with Mitr, and read it back.

> **ASR policy:** make the Thai transcript with the **Descript MCP only** (`import_media` → `transcribe_audio_video` → `wait_for_job` → `export_transcript` SRT). Do not use FilmCraft `sequence.transcribe` or any other speech-to-text tool. Thai is not in Descript's language list, but auto-detect still transcribes it.

## Current channel style (both sequences)

For the shared one-project/two-sequence workflow:
- `Main 16x9` (1920×1080): Mitr Bold, **size 56**, current caption margin `0.19`.
- `Short 9x16` (1080×1920): Mitr Bold, **size 56**, current caption margin `0.45`.
- Use one line and at most **14 Thai characters per cue** in both sequences. These values supersede the legacy 16:9 `64` / margin `0.08` and 9:16 `72` / margin `0.22` defaults. Margins position text rather than change its size; verify them on a rendered frame and adjust for the composition if needed.

### References (`references/`)

- `filmcraft-srt-import.md`: import routes (headless or live app), facts about the control channel, and consent rules.
- `recon-brief-template.md`: brief for subagents that pick the final text per speech chunk from two ASR engines (rules + glossary).

## Many clips cut from long streams (batch highlights)

Lesson from Armigon 2026-11 (46 clips × 16:9 + 9:16, 1,118 cues). The user reported "ซับไม่ตรงเสียง" and "ถอดคำผิด". The cause was **our own SRT build**, not the import:
- cue times came from ASR segments of the **uncut** source, shifted by the cut plan, then split **by character share**: cues drifted 0.5–2 s and long stretches had no cue (v01-02: 9.6–27.7 s);
- a segment that straddled a cut was reused **whole** on both sides (32 places): duplicate lines;
- one fast ASR pass (Whisper turbo, no proofreading): 87–118 lines with Chinese/Korean/Russian letters or `�`, mangled names (ค่าตะโกน for ฆาตกร, อาเมกอน for อาร์มิกอน), hallucinations ("ขอบคุณที่รับชม");
- 68% of cues were over 14 characters, so the 9:16 track was shrunk to size 32 instead of 56.

Rebuild rules (pipeline in `scripts/`, run in order; each reads/writes `SUBFIX_DIR`):
1. `edit_audio_from_plans.py`: render each clip's **edited** dialogue audio (concat the kept source segments). Check it against a timeline audio export once: lag must be ≈ 0 (Armigon: 0.001 s).
2. `transcribe_two_engine.py`: Silero VAD on the edited audio (chunks ≤ 3.5 s) → transcribe every chunk with **two engines** (Thai fine-tune `biodatlab/whisper-th-large-v3-combined` converted to CTranslate2, and `large-v3`) via faster-whisper `BatchedInferencePipeline` with `clip_timestamps` (~10 s per clip on an RTX 5060 Ti; the HF `pipeline` was 5× slower and hung when 3 ran in parallel).
3. Reconcile text per chunk with subagents using `references/recon-brief-template.md` (fill the glossary per channel: names, game terms). Output `recon/<id>.json` = one entry per chunk `{i,text,conf:ok|check,note}`; never invent words absent from both engines; mark context guesses `check`.
4. `build_srt_aligned.py`: split each chunk into ≤ 14-character pieces (phrase spaces, then pythainlp words), time every piece with wav2vec2-th **CTC forced alignment inside its chunk**, merge/borrow for < 0.5 s cues, strip foreign script and speaker dashes.
5. `compare_srt_sets.py` (old vs new, energy drift + text agreement with engine B) and `caption_lint.py`. Armigon result: text agreement 0.55 → 0.82 (46/46 clips better), cues starting > 0.4 s off speech 133 → 39, foreign/`�` 87 → 0.
6. `apply_subs_live.py`: back up the `.fcproj`, then in the live app replace `TH Subs` in **both** `-vdo` and `-short` sequences, set the style (56 / margin 0.19 and 0.45), read back count + first/last text, `file.save`, render one frame of each format and look at it.
7. Hand the user `listen_list.md` (every `check` cue with its time and the other engine's reading). Two engines agreeing is evidence, not proof.

Still open from that run: a Whisper-word-timestamp check suggested +0.2–0.8 s late starts on some clips while the energy check said 0.00–0.07 s; resolve by listening, not by one metric.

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
   python $K/caption_lint.py "$W/<job>.srt"
   ```
   Check game terms, champion names, numbers, and rude words that ASR often mangles (for example `Chain` vs `Shen`, `Timo` vs `Teemo`, `Mortikaiser` vs `Mordekaiser`, `Devia`). Flag any unconfirmed cue or proper noun for a listen-through against the source audio before burn-in export; ASR text is a draft until someone listens to it.
4. Import and style the captions. First check whether FilmCraft has the project open:
   ```bash
   python $K/filmcraft_control.py status
   ```
   - **Project not open:** import headlessly. Exit 3 means a track named `TH Subs` already exists: pass `--replace` to swap it.
     ```bash
     python $K/import_srt_filmcraft.py --project "$P" --srt "$W/<job>.srt" --format 16x9   # or 9x16
     ```
   - **Project open in FilmCraft:** do not write the file headlessly, because the app's next save overwrites it. Ask the user to save and close FilmCraft. Then relaunch it with the authenticated control channel and import into the open window:
     ```bash
     python $K/filmcraft_control.py launch --project "$P"          # exit 2 = project still open elsewhere
     python $K/import_srt_filmcraft.py --live --srt "$W/<job>.srt" --format 16x9
     ```
     The track appears in the timeline right away, and the script runs `file.save`.
   - **Multi-sequence project (batch):** never create new sequences (`file.newSequence` / `file.newSequenceFromClip`) or re-import exported videos when adding subtitles. List existing `"type": "Sequence"` items and import each `.srt` directly into its sequence:
     ```bash
     "$F" inspect project --project "$P" --compact   # filter items where type == "Sequence"
     python $K/import_srt_filmcraft.py --project "$P" --sequence <seqId> --srt "$W/<clip>_th.srt" --format 16x9 --replace
     ```
     Move source `"type": "Movie"` items into a `Footage` bin (`file.newBin` + `file.moveToBin`) so the project root shows only the sequences (e.g. 12 sequences, not 24 mixed items).
5. Replacing subtitles: delete the old caption track, do not only disable it (`captions.deleteTrack {"track":id}`), so the old text can never burn in again. Back up the project first.
6. Optional: fix cues in place with `exec captions.setText '{"caption":id,"text":"..."}' --save` and `captions.delete '{"captions":[id]}' --save`. Then write the corrected SRT back:
   `exec captions.export '{"path":"<W>/<job>_th_final.srt","track":id}'`.
7. Export with burned-in captions, an SRT sidecar, or both:
   ```bash
   "$F" exec file.exportMedia '{"path":"C:/Users/pc-server/OpenBot/Shared/filmcraft/exports/16x9/<job>.mp4","preset":"YouTube 1080p Full HD","burnCaptions":true,"captionSidecar":"srt","wait":true}' --project "$P"
   ```

### Command reference

- `captions.import {"path","name","language":"th"}` returns `{"captions":n,"track":id,"sequence":id,"warnings":[]}`
- `captions.list` returns tracks with `id`, `label` (C1), `name`, `style`, and `captions[{id,in,out,text}]`
- Current channel style: `captions.setStyle {"track":id,"font":"Mitr","fontStyle":"Bold","size":56,"outline":6,"outlineColor":"#000000","background":false,"anchor":"bottom","margin":0.19}` for `Main 16x9`; use the same settings with `margin:0.45` for `Short 9x16`.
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
- **`size` scales with frame height.** The current channel standard is Mitr Bold size `56` for both 16:9 and 9:16. Do not use the retired `64` / `72` size defaults. Current margins (`0.19` / `0.45`) are sequence-layout values; verify the rendered frame after changing them.
- **Vertical `0.45` margin sits near the game-to-avatar boundary.** In `Short 9x16` stacked layouts, inspect a dense-HUD frame (e.g., heart/item bar at the bottom of the game band); if captions clip the HUD, adjust `margin` slightly (e.g., `0.42`–`0.44`) and re-verify.
- **Re-running `captions.import` adds a second track** with a new id instead of replacing the old one. Delete the old track first (`--replace` does this).
- **`captions.import` writes to the active sequence.** Open the correct sequence first.
- **Do not duplicate sequences when adding subtitles.** Adding captions with `captions.import` (or `import_srt_filmcraft.py --sequence <id>`) attaches a `C1` track directly to the existing sequence. Creating a new sequence or importing a burned-in export back into the project turns 12 sequences into 24 items.
- **`exec` without `--save` is not saved.** A later `render` or `export` reloads the file and will not show the edit.
- **`setText` and `setStyle` print `null` when they succeed.** Confirm with `captions.list`.
- **The live app needs a token on both sides.** `filmcraft.exe --control 9876` serves the port only when env `FILMCRAFT_CONTROL_TOKEN` (64 hex) is set. `filmcraft-cli --bridge 127.0.0.1:9876` must send the same token. `filmcraft_control.py` keeps the token in `%LOCALAPPDATA%\hermes\filmcraft-control-token`. A double-clicked app has no control port, and v0.21.0 has no menu item for importing captions.
- **`filmcraft-mcp-server` v1.1.6 live mode sets no token**, so `run_commands live=true` cannot connect to FilmCraft 0.21.0. Use the scripts here instead.
- **Descript text is a draft.** It mangles English champion/game names (e.g. `Chain` for `Shen`) and numbers and can drop words; flag uncertain terms and listen through before burn-in export.
- **Short cues (< 0.5 s) and leading `ๆ`:** Flashing sub-0.5 s cues or splitting `ๆ` onto a new cue/line hurts readability; `caption_lint.py` checks both automatically.
- **Cue timing from text length drifts.** Proportional splits were 1–2 s off on Katy404 Day 53. Once the cue text is final, measure the times on the exported audio with `katy404-series-workflow/scripts/align_cues_to_edit.py` (Thai wav2vec2 forced alignment), then replace the track. It measures timing only and is not a transcript source, so the Descript-only text rule still applies.
- **If the Descript tools are missing or fail with a sign-in error**, test the `descript` MCP server and ask the user to sign in. Do not silently fall back to another ASR: the Armigon 2026-11 fix used the local two-engine pipeline because Descript was unavailable, and that must be stated in the report as a deviation.
- **Never build cue times from the uncut source.** Transcribe and align the edited audio; a segment that crosses a cut must be split by real timing, never copied to both sides.
- **Proofread is not optional for batch jobs.** Shipping 46 clips with one unreviewed ASR pass produced the "ซับผิด/ไม่ตรงเสียง" complaint; deliver a listen list with every batch.
- **An open FilmCraft window keeps the version it loaded.** Saving a `.fcproj` from outside does not reload the app; close it without saving (or use Revert) and reopen before checking subtitles.
