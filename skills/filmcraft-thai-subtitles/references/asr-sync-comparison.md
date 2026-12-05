# Comparing Thai ASR/subtitle pipelines for audio sync

Use when the user asks which tool (WhisperX, faster-whisper, a third-party "whisper skill") gives subtitles that match the Thai voice best, before replacing the default pipeline.

## Ground truth without listening: the gap test

There is no reference transcript, and energy checks are weak on game audio (music keeps the level up). Make timing ground truth instead:

1. Pick cut points that lie **inside a word in two independent ASR runs** (WhisperX word spans AND faster-whisper word spans, >=0.15 s from each word edge) and write them as a JSON list of times rounded to 0.02 s (`speech_points.json`). Energy alone picks points in game music, where no cue should start, and using one model's words biases the test toward that model.
2. `python scripts/make_gap_test.py audio16k.wav gap16k.wav truth.json --end 95 --gap 0.8 --every 4 --speech speech_points.json` inserts 0.8 s of silence at each point; speech resumes at an exactly known `resume` time.
3. Run every candidate pipeline on `gap16k.wav` (same file, same language `th`).
4. `python scripts/score_gap_test.py truth.json A=a.srt B=b.srt ...` reports per pipeline: cue count, max glyphs, median duration, onset error at resume points (median / p90 / share within 0.2 s / missed), and **bleed** = cues on screen through >=50% of a silent gap.

Lower onset error and zero bleed = better sync. Judge text quality separately: count non-Thai junk (Latin words that are not game terms, Devanagari, etc.) and obvious mishearings. Report both; do not pick a winner on timing alone.

## Candidates and how to run them fairly

| Pipeline | Timing granularity | Notes |
|---|---|---|
| WhisperX large-v3 + `airesearch/wav2vec2-large-xlsr-53-th` + `--return_char_alignments` -> `whisperx_short_srt.py` | character | current default |
| faster-whisper word timestamps (`asr_words_th.py`) -> `words_to_short_srt.py` | word (chars interpolated inside a word) | fallback |
| whisper-skill `transcribe.py --format srt` | **segment only** | writes `segment.start/end`; its `word_timestamps=True` result is discarded, so cues are whole sentences |
| whisper-skill settings + words kept -> short builder | word | isolates whether its settings (beam 5, VAD min silence 500 ms) help, separate from its SRT writer |

- To give a third-party tool its best shot, run it in its own venv from its own `requirements.txt`, then add only what it needs to start; note every fix you had to make.
- whisper-skill setup: it pins `faster-whisper>=1.0,<1.1` (gets PyAV 12); install `requests` too (its requirements omit it and the import fails without it); on CUDA put `cublas64_12.dll`/cuDNN 9 on PATH by prepending the `nvidia/cublas/bin`, `nvidia/cudnn/bin`, `nvidia/cuda_nvrtc/bin` folders of a venv that has the NVIDIA wheels; pass `--model` as a folder containing `model.bin` (the HF cache snapshot of `Systran/faster-whisper-large-v3` works).
- faster-whisper 1.2.1 with PyAV 19 fails on a file path (`open() got an unexpected keyword argument 'metadata_errors'`): pass a decoded float32 array (`asr_words_th.load_audio`) or use the tool's own pinned venv.
- Run GPU jobs one after another on the 4 GB GTX 1650 (background `terminal` job with notify); parallel runs exhaust VRAM.

## After the verdict

- Switch the default only to the pipeline that wins on onset error and bleed without losing text quality; keep `whisperx_short_srt.py` as the cue builder if the winner provides word/char times.
- Re-run the chosen pipeline on the real (gap-free) audio, rebuild short cues, `verify_srt_sync.py`, then re-import with `--replace` after a `.fcproj` backup.
- Tell the user the numbers, which tool won, and that nobody has listened through every cue.
