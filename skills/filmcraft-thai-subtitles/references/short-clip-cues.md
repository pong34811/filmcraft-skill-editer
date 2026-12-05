# Short-clip Thai cues that match the audio

Verified on Katy404 "ลิงตีสู้มอติไคเซอร์" (LoL talk, 189 s, 16:9 @60): 35 long cues → 98 short cues, re-imported live with `--replace`.

## Why the long version happened

- Splitting by WhisperX *segments* (or a 36-glyph 16:9 limit) gives 3-4 s cues of whole clauses; viewers of short clips read faster than that and the text drifts ahead of/behind the speaker.
- Short cues need timing per word. Segment times (`--no_align`) cannot be split honestly — never divide a segment's duration evenly across words.

## Timing source

- Run WhisperX with Thai alignment and character spans:
  `whisperx.exe audio16k.wav --model large-v3 --language th --device cuda --compute_type float16 --batch_size 4 --chunk_size 10 --vad_onset 0.3 --vad_offset 0.25 --align_model airesearch/wav2vec2-large-xlsr-53-th --return_char_alignments --output_format json --output_dir wx10`
- `--chunk_size 10` gave 11 segments vs 4 with the default 30 and recovered speech (63-70 s) the default run dropped. 189 s took ~4 min on the GTX 1650 (12 min first run incl. model downloads).
- Check `"".join(chars) == text` per segment (true for all 11 here). The aligner sometimes stretches one char over a pause (e.g. a tone mark spanning 1.7 s) — cap each char at 0.35 s.

## Builder: `scripts/whisperx_short_srt.py`

Run with the interpreter that has PyThaiNLP **and deepcut** (`agent-edite-davinci_resolve/.venv`):

```
python scripts/whisperx_short_srt.py wx10/audio16k.json short_th.srt short_report.json --end-frame <durationFrames> \
  --fix "หงุดหยิด=หงุดหงิด" --fix "คำนวน=คำนวณ" --term Wukong --term Mordekaiser
```

| Knob | Default | Meaning |
|---|---|---|
| `--max-chars` | 14 | glyphs per cue (tone/vowel marks count as in `caption_lint.py`) |
| `--max-sec` / `--min-sec` | 1.8 / 0.5 | display clamp |
| `--pause` | 0.25 | gap between words that forces a new cue (sync with breaths) |
| `--merge-chars` | = max-chars | a cue squeezed under min-sec merges into a neighbour only if it still fits |
| `--max-char-sec` | 0.35 | cap on a stretched aligned char |
| `--fix old=new` | — | spelling fix; new text takes the old text's aligned span |
| `--term` | — | keep names/game terms as one token |

- Tokenizer: `deepcut` splits Thai into real words (`newmm` returned chunks like จังหวะเขาน่าจะแบบเขาน่าจะ = 25 chars that can't fit 14). Custom words need `pythainlp.util.Trie`, not a list (`'list' object has no attribute 'prefixes'`).
- Cue start = first aligned char of its first word; end = last char of its last word, never into the next cue (2-frame gap).
- Result here: 98 cues, max 14 chars, 0.28-1.5 s; 11 cues stay < 0.5 s where speech is genuinely fast (merging would break 14).

## Sync checks (both, plus a look)

1. `scripts/verify_srt_sync.py short_th.srt audio16k.wav --report sync.json` — energy-based: flags cues over silence or > 0.4 s from a speech onset. Exit 1 on flags. Weak on game audio (music keeps energy up): it proves "on sound", not "right word".
2. Cross-model check: run `scripts/asr_words_th.py` (faster-whisper word times) on the same WAV and compare each cue's first word to the nearest matching word start. Here: median 0.07 s, 44 of 55 matched cues within 0.3 s; outliers were prefix mismatches between the two transcripts.
3. Render 3 frames (start/mid/fast speech) and read them with `vision_analyze`.

Still tell the user nobody has listened through every cue.

## Applying to FilmCraft

- Back up the `.fcproj`, then `import_srt_filmcraft.py --live --sequence <id> --replace --srt short_th.srt --format 16x9` (or `--project` when the app is closed). `--replace` deletes the old `TH Subs` track so there is only one.
- 16:9 keeps size 64 / margin 0.08; short cues render as one short centred line.
