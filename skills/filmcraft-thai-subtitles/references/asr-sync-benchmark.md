# Which Thai ASR path keeps subtitles in sync (benchmark)

Run 2026-12-05 on Katy404 "ลิงตีสู้มอติไคเซอร์" (LoL talk over game audio, first 95 s), GTX 1650 4 GB.
Artifacts: `C:\Users\pc-server\OpenBot\Shared\filmcraft\qc\asr-benchmark\`.

## Decision

**Use WhisperX large-v3 + `airesearch/wav2vec2-large-xlsr-53-th` character alignment + `scripts/whisperx_short_srt.py`.** It won on every sync metric. Do not switch to whisper-skill (github.com/215meng/whisper-skill); its output is segment-level and the slowest.

## Method: silence-insertion ground truth

- `scripts/make_gap_test.py in16k.wav gap16k.wav truth.json --end 95 --gap 0.8 --every 4 --speech speech_points.json` inserts 0.8 s of silence at points that both WhisperX and faster-whisper place inside a word (`speech_points.json` = times inside words in both models). Speech resumes at an exactly known time.
- `scripts/score_gap_test.py truth.json name=file.srt ...` measures per gap: onset error (nearest cue start within -1.0/+1.5 s of resume), missed (no cue starts near resume), bleed (a cue on screen for >= half the silent gap).
- Energy-only checks (`verify_srt_sync.py`) passed every pipeline here because game audio never goes quiet — they cannot rank sync. The gap test can.
- 11 gaps is a small sample; re-run with another `--every`/offset for more points when a decision is close.

## Results (11 gaps)

| Pipeline | Cues | Max chars | Median cue | Onset median | Within 0.2 s | Missed | Bleed | Runtime |
|---|---|---|---|---|---|---|---|---|
| A whisper-skill as-is (segment SRT) | 19 | 76 | 4.44 s | 1.10 s | 0/11 | 9 | 11/11 | 9.5 min |
| A2 WhisperX segment SRT | 14 | 143 | 6.21 s | 0.16 s | 4/11 | 4 | 5/11 | — |
| B whisper-skill settings, words → `words_to_short_srt.py` | 70 | 14 | 0.84 s | 0.27 s | 4/11 | 3 | 5/11 | 12 min |
| D faster-whisper turbo words (`asr_words_th.py`) → short | 84 | 14 | 0.73 s | 0.28 s | 2/11 | 0 | 8/11 | 2 min |
| **C WhisperX chars → `whisperx_short_srt.py`** | 102 | 14* | 0.57 s | **0.08 s** | **6/11** | 1 | **2/11** | 6 min |

*one indivisible token reached 17 (`มอร์มอร์ดิไคเซอร์`); fix the spelling with `--fix` so it splits.

Why C wins: the wav2vec2 aligner places each Thai character on the audio; faster-whisper word times come from cross-attention and are spread evenly over multi-char tokens (`asr_words_th.build_words` interpolates), so starts lag ~0.3 s and cues straddle pauses (bleed).

## whisper-skill findings

- `transcribe.py` calls faster-whisper large-v3 (`beam_size=5, word_timestamps=True, vad_filter=True, min_silence_duration_ms=500`) but `write_srt` writes **segments only** — word times are computed and discarded. 3-7 s cues, up to 76 chars.
- Text quality on Thai gaming talk was worse: invented words ("subsequent", "nächsten", Devanagari), spaced-out syllables, and one 28 s segment (65-93 s). WhisperX's chunked run had none of these.
- Setup on this machine needed: its own venv (`pip install -r requirements.txt` pins faster-whisper 1.0.3 / PyAV 12 — our 1.2.1 venvs fail with `open() got an unexpected keyword argument 'metadata_errors'` on file input), extra `pip install requests` (missing from requirements), and the cuBLAS/cuDNN DLL folders on `PATH` (`Library cublas64_12.dll is not found`). `--model` must point to an existing CTranslate2 dir (e.g. the HF cache `models--Systran--faster-whisper-large-v3/snapshots/<hash>`); without the bundled model dir it crashes on `Path(None)`.
- `scripts/whisper_skill_words.py` reproduces its settings and keeps the words, for re-testing.

## When to re-run the benchmark

- New ASR model/tool proposed, different channel/voice, or users report drift. Feed each candidate's SRT to `score_gap_test.py`; prefer lowest onset median and bleed, then fewest missed.
