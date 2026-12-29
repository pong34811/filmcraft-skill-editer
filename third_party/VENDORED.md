# Vendored third-party skills

Checked 2026-12-29. Files are unchanged copies of the upstream commit, except for what "Left out" names.

| Folder | Upstream | Version | License | Copied | Left out |
|---|---|---|---|---|---|
| `whisper/` | https://github.com/TerminalSkills/skills | 1.1.0, `7e76370` | Apache-2.0 | `skills/whisper/SKILL.md` | other skills |
| `descript-skills/` | https://github.com/descriptinc/skills | `5f12371` | MIT | whole repository, with `references/` | - |
| `hyperframes/` | https://github.com/heygen-com/hyperframes | v0.10.81, `c2ec3b8` | Apache-2.0; bundled fonts under OFL (texts beside them) | the 10 folders in `skills/` | `skills/community/`; 19 sounds, see below |
| `astral/` | https://github.com/astral-sh/agent-plugins | 0.1.0, `5909ea5` | MIT or Apache-2.0 | `plugins/astral/skills/`: `ruff`, `ty`, `uv` | manifests, `.lsp.json` |
| `caveman/` | https://github.com/JuliusBrussee/caveman | v5.1.0, `35c0b30` | Apache-2.0; parts from before 3.0.0 under MIT (`LICENSE-MIT`) | the 22 folders in `skills/` with a `SKILL.md`, `NOTICE` | hooks, agents, programs, build files in `skills/` |

- `astral/` and `caveman/` are for OpenCode only. Claude Code and Codex get them as plugins; keep the versions equal.
- Agents find these skills through the pointers that `scripts/link_skills.py` writes.
- `ramdy-creator-bootcamp/` has no `SKILL.md`, so no agent lists it. Open its files by path.
- **Sounds left out:** `media-use/audio/assets/sfx/*.mp3` come from Pixabay. Its license does not allow sharing the files on their own, and this repository is public. `media-use` still searches Openverse; offline it skips the cue and says the file is missing. Do not add the files here.
- **HyperFrames program:** the skills start the newest `hyperframes` CLI from npm. For the matching release add `--cli-version 0.10.81` after `plugin-cli.mjs`. The skills ask before they send a usage note to HeyGen; the person may say no.
- `reverse-any-video` needs a paid HyperFrames plan.

## Update

1. Replace the folder with the same files from the new upstream commit, and read the license again.
2. Update the table above, `docs/third-party-skills.md` and `README.md`.
3. Run `uv run --no-sync python scripts/link_skills.py`, then pytest.
