# WhisperX Timing and Thai Cueing for FilmCraft

## Map audio time to the active sequence

- Read the running FilmCraft process path, then inspect the exact project and `activeSequence`; do not assume the shared-work copy is the one open in the app.
- If the active sequence contains one clip at timeline start 0, `sourceIn` 0, and full source duration, source timestamps map directly to sequence time. Confirm this from `inspect sequence` before extracting from the source.
- Otherwise export the active sequence mix to WAV, then downmix with `ffmpeg -ac 1 -ar 16000`. This preserves edit offsets and gaps.
- For MOV sources with data streams, select audio explicitly: `-map 0:a:0 -vn`.
- Inspect the actual audio end/silence; do not create captions through silent tail frames.

## Choose the timestamp mode

| WhisperX mode | Timing claim | Safe use |
|---|---|---|
| `--no_align` | Segment-level only | Keep segment timestamps intact; do not distribute one segment's duration evenly across its words or split it while claiming word sync. |
| `--align_model <id>` | Model-specific alignment | Use only after timing has been tested on representative Thai speech; upstream has no default Thai aligner. |
| `--return_char_alignments` | Character spans from the selected aligner | Check that concatenated aligned characters equal the transcript and inspect spans for gaps, overlaps, and implausibly long characters; it is not proof of accuracy. |

- Run a representative excerpt before a long job. For long speech, test `--chunk_size` choices and compare transcript coverage; never treat chunk boundaries as word boundaries.
- If a timing model is not validated, label timings honestly as segment-level or machine-estimated. Do not promise word-accurate sync.
- Spot-check subtitles against audible speech at the beginning, middle, end, and around long silences/VAD gaps. If audio cannot be reviewed, disclose that the transcript remains an ASR draft.

## Build readable cues without changing timing silently

- Use the target sequence fps (normally 60) and clamp cue ends to the actual `durationFrames`.
- Aspect-ratio defaults for this workflow: 16:9 uses up to 36 glyphs per cue; 9:16 uses up to 14 Thai characters, with shorter screen time and appropriate style/margin.
- Thai text usually has no spaces between words. Keep spaces around Latin game terms, but avoid splitting a Thai lexical word at an arbitrary character boundary.
- `words_to_short_srt.py` consumes the timed-word JSON produced by `asr_words_th.py`; raw WhisperX JSON has a different schema. Never pass raw WhisperX output to it or fabricate timings to fit its schema.
- When only segment-level times exist, preserve WhisperX's segment SRT. If line length/readability requires splitting, obtain validated word/character timings or manually retime against audio first.
- After spelling fixes, check every name, game term, numeral, repeated phrase, and possible VAD omission. Retain a record of any correction that affects confidence; timing can be retained for same-duration spelling corrections only.

## Validate before FilmCraft import

- Validate monotonic start/end times, no unintended cue overlaps, sequence bounds, non-empty Thai text, and profile-specific glyph limits.
- Render one or more caption frames and inspect line fit, Thai combining marks, and safe margins.
- Read back `captions.list`; confirm active sequence, track language/style, and imported count match the SRT.
- If the desktop app has the project open, do not save a headless modification to the same `.fcproj`; its in-memory state can overwrite it on the next save. Use an authorized live bridge or wait until the user saves/closes the project.
