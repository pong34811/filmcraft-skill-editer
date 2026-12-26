# Vendored: ffmpeg-skill

- Upstream: https://github.com/kajisho5/ffmpeg-skill (MIT, see `LICENSE`)
- Upstream commit: `b94e605` (2026-12-10), plugin version 4.40.16
- Copied: `SKILL.md`, `scripts/`, `references/`, `templates/`, `mcp/`, `docs/contract.md`, `docs/defect-guards.json`, `LICENSE`
- Not copied (repo dev only, ~116 MB): tests, fuzz, benchmarks, evals, demos, site, assets, CI, rest of `docs/` (the scripts only cite `docs/design-decisions.md` in comments)
- Local amendment: added `version: 4.40.16` to the frontmatter (repo rule). The long upstream `description` is kept as is: it is the trigger text.
- Local amendment (`scripts/_common/probe.py`, `rms_envelope`): optional `numpy` fast path (~9.29× faster on 10-min 16 kHz audio, max abs diff `1.11e-16`), with automatic fallback to the original pure-Python loop when `numpy` is not installed.
- On this Windows host run the scripts with `uv run --no-sync python <skill-dir>/scripts/<name>.py` (SKILL.md says `python3`; for optional local Whisper in `_common/asr.py`, use `uv run --group asr`).
- Update: re-clone upstream, re-copy the same list, re-add the `version` line, bump it to the upstream version.
