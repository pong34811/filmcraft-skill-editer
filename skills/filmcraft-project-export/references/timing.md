# Stage timing

Run from the repository root in PowerShell 7. Use a fresh local job folder and
the original read-only snapshot with its source media online. Do not run this
example in a delivery folder. The wrapper appends one JSON object per command
to the job's _qc/timing.jsonl. elapsed_s includes process startup and model
loading, excludes outer uv setup and log I/O. Streams pass through. A launch
failure returns 127. Log errors warn without changing the child status.
A bare python uses the wrapper interpreter. Pass an absolute executable path
for a different interpreter. Direct script invocations do not log.

## Baseline on 2026-12-29

Base 245b5d7, Windows i7-12700, RTX 5060 Ti (16311 MiB), Python 3.12.16,
FilmCraft CLI 0.21.1, FFmpeg 9.1, local C: environment and outputs, D: sources.
One successful sample each, in the order below. No warm-up protocol.
Models already cached, no ASR output cache. The initial failed ASR launch
(exit 1, wrong interpreter) is excluded. Use the same model snapshots and
compare fresh outputs separately from any cache hits.

| Stage | Seconds | Work verified |
|---|---:|---|
| export | 63.0252473 | NVENC, 188 then 3861, TH Subs, no offline media |
| asr | 25.3433888 | 30.000 s WAV, CUDA float16, 12 chunks |
| align | 18.3505995 | ASR draft, no recon, 24 cues |
| qc | 3.8951862 | two 30.016 s MP4s, 1800 frames each at 60 fps, -14.2 LUFS |
| copy | 0.5891242 | C: to empty C: folder, 59541461 + 46506657 bytes, SHA-256 and probe |

The export uses the saved captions independently of the ASR/align benchmark.
These are stage measurements, not a single edit duration. Keep the original
media references available. Check SHA-256 before rerunning.

- v04-01.wav: BD1F84BC0D229CB2A8E4C26A95255D8DB682D358370F39F8FAA525DFB593FF4F
- Project: 3B93C83C371490EA74208BB5CCEBF704F20086DF899E1C6B2F0F6A71E6678C2A
- Systran/faster-whisper-medium: 08e178d48790749d25932bbc082711ddcfdfbc4f
- Systran/faster-whisper-large-v3: edaa852ec7e145841d8ffdb056a99866b5f0a478
- airesearch/wav2vec2-large-xlsr-53-th: 3155938c549b23eee16b1d4b55dcb161b7fe4bcf

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:UV_PROJECT_ENVIRONMENT="$HOME/tools/venvs/filmcraft-skill-editer"
$env:FILMCRAFT_CLI="C:/Program Files/FilmCraft/filmcraft-cli.exe"
$env:HF_HUB_OFFLINE=1
$env:PYTHONUTF8=1
uv sync --locked --group asr --group align
$py="$env:UV_PROJECT_ENVIRONMENT/Scripts/python.exe"
$b="D:/footage-cache/armigon/2026-11"
$j="$env:TEMP/pong34-$([guid]::NewGuid())"
$env:SUBFIX_DIR="$j/subs/subfix"
$t="$PWD/skills/filmcraft-project-export/scripts"
$timer="$t/time_stage.py"
$sub="$PWD/skills/filmcraft-thai-subtitles/scripts"
New-Item -ItemType Directory "$j","$j/export","$j/_qc","$env:SUBFIX_DIR/wav" | Out-Null
Copy-Item "$b/assets/subfix/wav/v04-01.wav" "$env:SUBFIX_DIR/wav"
Copy-Item "$b/armigon-2026-11-highlights_before_subfix.fcproj" "$j/bench.fcproj"
Get-FileHash "$j/bench.fcproj","$env:SUBFIX_DIR/wav/v04-01.wav"
'[{"sequence":188,"preset":"YouTube 1080p Full HD"},{"sequence":3861,"preset":"YouTube Shorts 1080×1920"}]' | Set-Content "$j/manifest.json" -Encoding utf8NoBOM
uv run --no-sync python $timer --job $j export -- $py "$t/filmcraft_export_all.py" --project "$j/bench.fcproj" --manifest "$j/manifest.json"
uv run --no-sync python $timer --job $j asr -- python "$sub/transcribe_two_engine.py" --dir $env:SUBFIX_DIR --th-model medium --b-model large-v3 v04-01
if ($LASTEXITCODE -eq 0) {uv run --no-sync python $timer --job $j align -- python "$sub/build_srt_aligned.py" v04-01}
$files=(Get-ChildItem "$j/export/*.mp4" | Sort-Object Name).FullName
uv run --no-sync python $timer --job $j qc -- python "$PWD/skills/katy404-series-workflow/scripts/closeout_qc.py" @files --strip-dir "$j/_qc"
uv run --no-sync python $timer --job $j copy -- python "$PWD/skills/youtube-downloader/scripts/stage_copy_verify.py" "$j/export" "$j/copied"
Get-Content "$j/_qc/timing.jsonl"
```

## Comparison (245b5d7 vs 64073a6) on 2026-12-29

Alternating 3-round run (`old1 → new1 → old2 → new2 → old3 → new3`) using the
same Armigon dataset, SHA-256 hashes, `time_stage.py` wrapper, and fresh job
folder per round (`C:\Users\warit\pong34-bench\results.jsonl`, 39/39 runs exit 0).
All `new` runs went through `fc` (`exit_code: 0`, `child_exit_code: 0`).
`old` = `245b5d7` (pre-Step 1), `new` = `64073a6` (PR #13 merge; PR #14 `3ca062f`
is docs-only and did not modify any stage script).
Rounds 1–2 and `new3 export-jobs1` were run by `opencode-katy`; the remaining
7 commands of `new3` (`export-jobs2` to `copy`) were completed by `google-katy`.

GPU note (`nvidia-smi` recorded before every run): `RTX 5060 Ti (16,311 MiB)`
with `DaVinci Resolve` and `NVIDIA Broadcast` open (not closed). VRAM used
before runs was ~9,067–9,217 MiB (rounds 1–2, `old3`, `new3 export-jobs1`) and
~8,000–8,014 MiB (`new3` remaining 7 runs); GPU util was 3–12% except `old1 align`
(40%).

| Stage / case | Old `245b5d7` median (min–max) s | New `64073a6` median (min–max) s | Delta | Verified |
|---|---:|---:|---:|---|
| export (fresh, `--jobs 1`) | 52.524 (50.866–54.301) | 53.367 (50.992–53.883) | +0.843 s (+1.6%) | 0 skips |
| export (fresh, `--jobs 2`) | 52.524 (50.866–54.301) | 48.600 (44.772–49.479) | −3.924 s (−7.5%) | 0 skips |
| export (rerun, unchanged) | 52.524 (50.866–54.301) | 1.452 (1.452–1.469) | −51.072 s (−97.2%) | `skips=2` (3/3) |
| asr (fresh / `--force`) | 13.229 (12.972–13.619) | 13.530 (12.897–16.249) | +0.301 s (+2.3%) | 0 cache hits |
| asr (rerun, cache hit) | 13.229 (12.972–13.619) | 1.109 (1.029–1.174) | −12.120 s (−91.6%) | `cache_hit=2` (3/3) |
| align (unchanged script) | 10.379 (9.885–10.863) | 11.711 (10.432–13.483) | +1.332 s (+12.8%) | exit 0 (3/3) |
| qc (unchanged script) | 3.689 (3.601–3.750) | 3.689 (3.625–4.075) | +0.000 s (0.0%) | exit 0 (3/3) |
| copy (BLAKE3 streaming) | 0.509 (0.505–0.580) | 0.485 (0.461–0.502) | −0.024 s (−4.7%) | `blake3=2`, 0 fallback (3/3) |

Notes:
- Fresh `export --jobs 1` (+1.6%) and fresh `asr --force` (+2.3%) are within normal variance; `align` was unchanged and showed higher variance in `new3` (`13.483 s`).
- `copy` used BLAKE3 in all 3 `new` rounds (`blake3: 2`, `sha256_warn: 0`).
- Compared to the single-sample baseline above, these medians reflect warmed OS/model caches and the alternating `old`/`new` protocol.

### `SKILL.md` size (`245b5d7` vs `3ca062f`)

All 13 `SKILL.md` files are now ≤ 150 lines. Total across all 13 skills
decreased from **1,405 lines / 164,623 bytes** to **1,364 lines / 148,892 bytes**
(−41 lines, −15,731 bytes, −9.6%). The 3 trimmed skills (`ffmpeg-skill`,
`filmcraft-project-export`, `filmcraft-thai-subtitles`) decreased from
**73,150 bytes** (521 lines) to **53,935 bytes** (428 lines, −26.3%), while
`filmcraft-clip-covers` (+3,215 bytes from `dc23243`) and `youtube-downloader`
(+269 bytes from PR #13/#14) grew slightly.

