# Vendored: ffmpeg-skill

- Upstream: https://github.com/kajisho5/ffmpeg-skill (MIT, see `LICENSE`)
- Upstream release: `v5.5.2`, commit `460e629` (checked 2026-12-29)
- Copied: `skills/ffmpeg-skill/SKILL.md` and `LICENSE`. That one page is the whole skill since 5.0: the tools are a Rust program from npm, not files in this repo.
- Program: `npx -y ffmpeg-skill@5.5.2 <command>`. Needs Node.js, `ffmpeg` on PATH, and network access on the first run. The Windows program in the npm package is byte-identical to the one in the GitHub release (SHA-256 `4e4e977f…4d9093`), whose zip matches `SHA256SUMS`.

## Local amendments (`SKILL.md`)

- Added a `version` line to the frontmatter (repo rule). The long upstream `description` is kept: it is the trigger text.
- Pinned the program to the same version as the page, and warned that npx without a command runs `setup`.
- `ffmpeg-skill tools` instead of the bare command for the tool list, for the same reason.
- Pointed editing to FilmCraft and Thai subtitles to `filmcraft-thai-subtitles`.

## Dropped in 4.40.17 → 5.5.2

- `scripts/`, `mcp/`, `references/`, `templates/`, `docs/`: upstream removed the Python tools. The last copy is in git at `9a12a67`.
- NumPy fast path in `scripts/_common/probe.py`: the Python file is gone. `sync` on 5 min of 48 kHz audio gives the same offset (3.700 s) and confidence (0.984) in 0.44 s, against 1.75 s for 4.40.17 with NumPy.
- `references/request-table.md`: the new page has no request table to move out.

## Breaking changes that matter here

| 4.40.17 | 5.5.2 |
|---|---|
| `python scripts/<name>.py ...` | `ffmpeg-skill <name> ...`, or one `ffmpeg-skill edit` call for several changes |
| `python scripts/_contract.py doctor` | `ffmpeg-skill doctor` |
| `python mcp/server.py` | `npx -y ffmpeg-skill@5.5.2 mcp` (4 tools) |
| `check` without a platform judges as YouTube | only measures; name `--platform` |
| `export --preset tiktok` cuts at the platform's length | keeps the whole video; use `--duration` |
| `audio --denoise-strength N` | `--denoise-floor DB` |
| `redact --rect X:Y:W:H` | `--x --y --width --height` |
| JSON: `input_i`, `offset_s`, `"-inf"` | `lufs`, `offset_seconds`, `null` |
| 4.x saved plans | refused; make a new plan |
| your own whisper.cpp / faster-whisper engine | built-in model after `setup speech`, or `FFMPEG_SKILL_LISTENER` |

Full list: https://github.com/kajisho5/ffmpeg-skill/blob/v5.5.2/docs/changes-5.0.md

## Update

Copy the two files from the new upstream tag, re-apply the amendments above, set `version` and every `@5.5.2` pin to the new release, then update the version in every skill list (`scripts/check_versions.py` names them) and in `docs/third-party-skills.md`.
