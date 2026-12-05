---
name: whisperx-thai-subs
description: Use when a clip needs Thai subtitles, run WhisperX to SRT.
---

# WhisperX Thai Subtitles

Turn the speech in a clip into a Thai `.srt`, `.txt`, and `.json` draft with [WhisperX](https://github.com/m-bain/whisperX), then import the `.srt` into FilmCraft. FilmCraft's own `sequence.transcribe` supports only `en` and `auto`, so Thai subtitles come from this skill. The output is an ASR draft: proofread it before you publish it.

## When to use

- "ทำซับไทย" / "ถอดเสียง" / a clip needs Thai captions (role: chatgpt).
- Before 9:16 or 16:9 editors place subtitles in a sequence.

## Install (once per machine)

WhisperX needs Python 3.10–3.13 and ffmpeg on PATH. It is installed in its own venv:

```bash
py -3.12 -m venv "C:/Users/pc-server/tools/whisperx-venv"
"C:/Users/pc-server/tools/whisperx-venv/Scripts/python.exe" -m pip install -U pip
"C:/Users/pc-server/tools/whisperx-venv/Scripts/python.exe" -m pip install whisperx
```

Check it:

```bash
"C:/Users/pc-server/tools/whisperx-venv/Scripts/whisperx.exe" --help
"C:/Users/pc-server/tools/whisperx-venv/Scripts/python.exe" -c "import whisperx, torch; print(torch.__version__, torch.cuda.is_available())"
```

When you see a file named `INSTALLING.txt` in the venv, another agent is installing. Wait for it; do not start a second install.

## Steps

1. Pick the source: a clip in `G:\My Drive\FilmCraft\<channel>\<date>\` or `C:\Users\pc-server\OpenBot\Shared\filmcraft\input\`. Never write next to the source footage.
2. For a long clip, test 30 to 60 seconds first by cutting an excerpt with ffmpeg into the scratch folder.
3. Transcribe with Thai set explicitly and alignment turned off (WhisperX has no default Thai alignment model):
   ```bash
   "C:/Users/pc-server/tools/whisperx-venv/Scripts/whisperx.exe" "<clip>" \
     --language th --no_align --model large-v3 --chunk_size 6 \
     --device cpu --compute_type int8 --batch_size 4 \
     --output_dir "C:/Users/pc-server/OpenBot/Shared/filmcraft/subs/<job>" --output_format all
   ```
   - `--chunk_size 6` keeps each cue to about 6 seconds or less. With the default of 30, one cue can run about 28 seconds, which is too long for subtitles.
   - `--model small` is faster but less accurate; use `large-v3` for final subtitles.
   - Use `--device cuda` only when `torch.cuda.is_available()` prints `True` in this venv.
   - Bias names with `--hotwords "Katy404, League of Legends, Minecraft"`.
4. Or run the helper, which applies these defaults and writes to `subs/<job>/`:
   ```bash
   "C:/Users/pc-server/tools/whisperx-venv/Scripts/python.exe" \
     "C:/Users/pc-server/Desktop/filmcraft-skill-editer/skills/whisperx-thai-subs/scripts/transcribe_th.py" \
     "<clip>" --job <job>
   ```
5. Proofread the `.srt`: names, game terms, numbers, and swear words. Keep each line to 2 rows or fewer.
6. Import the subtitles into the active sequence:
   ```bash
   "/c/Program Files/FilmCraft/filmcraft-cli.exe" exec captions.import path="<file>.srt" language=th --project "<p>.fcproj" --save
   ```

## Verify

- The `.srt` file exists, is not empty, and contains Thai text.
- The last cue ends near the clip's duration. Compare it with `filmcraft-cli probe "<clip>"`.
- Spot-check the start, middle, and end against the audio.
- After import, `filmcraft-cli inspect sequence --project "<p>.fcproj"` lists a caption track.

## Pitfalls

- Without `--language th`, a music or English intro can make WhisperX pick the wrong language.
- On this machine, torch is the CPU build (`torch 2.8.0+cpu`) and the GPU is a 4 GB GTX 1650, so use `--device cpu`.
- `--no_align` gives timing per segment, not per word. Do not claim word-level sync.
- Do not use `--suppress_numerals`: it removes digits from the text.
- The first run downloads the model, about 3 GB for `large-v3`. Later runs use the cache.
- Diarization (`--diarize`) needs a Hugging Face token. Never put the token in this repo or in chat.
