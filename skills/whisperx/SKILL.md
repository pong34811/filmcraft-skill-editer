---
name: whisperx-transcribe
description: Use when you need Thai subtitles from video/audio. Transcribes with WhisperX and exports SRT.
---

# WhisperX Transcription

## When to use
Use when you need to transcribe Thai audio/video into subtitles (SRT) for FilmCraft projects. FilmCraft's built-in transcribe supports only `en` or `auto`, so WhisperX is used for Thai.

## Steps
1. Check if WhisperX is installed: `pip show whisperx`
2. If not installed, run: `pip install whisperx`
3. Make sure ffmpeg is installed (required by WhisperX).
4. Transcribe: `python -m whisperx "<input_media>" --language th --output_format srt --output_dir <output_dir>`
5. Verify the SRT file exists and contains Thai text.

## Verify
- `pip show whisperx` shows the package is installed.
- The output `.srt` file exists and is not empty.
- Open the SRT and confirm Thai subtitles are present.

## Pitfalls
- WhisperX requires ffmpeg. Install it if missing.
- The first run downloads a large model (several hundred MB).
- CUDA is recommended for speed; CPU works but is slow.
- FilmCraft transcribe does not support Thai; WhisperX is the alternative.
