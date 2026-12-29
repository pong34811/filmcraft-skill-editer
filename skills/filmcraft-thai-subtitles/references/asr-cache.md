# ASR cache and compute type

Read this when a transcript looks stale, when changing models or compute type, or when a rerun is slow.

## Cache

`transcribe_two_engine.py` stores each engine's text per clip in `<subs>/subfix/asr-cache/`. A hit loads no model and prints `[asr] cache hit <clip>`.

- The key covers the WAV SHA-256, model revision (or a fingerprint of a local CT2 folder), device, compute type, VAD and decoding settings, audio filter, and the faster-whisper, CTranslate2 and FFmpeg versions. Changing any of them transcribes again. Changing one model reruns that engine only.
- `--force` ignores the cache and existing `tx/` files, then refreshes both.
- Without clip IDs, a clip that already has `tx/<id>.json` is still skipped, even if its WAV changed. After re-cutting audio pass the clip ID or `--force`.
- Results from a CUDA out-of-memory fallback to CPU, and the first run that downloads a model, are not cached.
- Entries are raw drafts. Never edit them. Delete the folder at any time to free space.

## Compute type

`auto` uses `float16` above 6 GB VRAM and `int8_float16` at or below it. Override with `--compute-type float16` or `--compute-type int8_float16`.

Measured 2026-12-29 on RTX 5060 Ti 16 GB, faster-whisper 1.2.1, batch 8. Time is load + transcribe of 4 clips (135 s), mean of rounds 2 and 3. Peak is the added VRAM. CER is over 16 Armigon clips (702 s, 5,055 characters) against the proofread `recon/` text.

| Model | Compute type | Seconds | Peak VRAM | CER |
|---|---|---:|---:|---:|
| medium | float16 | 9.8 | 2,920 MiB | 41.7% |
| medium | int8_float16 | 11.6 | 2,184 MiB | 42.1% |
| large-v3 | float16 | 17.2 | 5,146 MiB | 30.5% |
| large-v3 | int8_float16 | 19.9 | 3,754 MiB | 33.0% |

`int8_float16` loads more slowly because the weights are quantized on every load. Transcription speed is about equal. Use it when free VRAM is short.

The reference text was drafted from an earlier large-v3 float16 run, so it favours that row: the large-v3 gap is not proof that int8 is worse. Medium was not used for the reference, and its two rows are effectively equal.
