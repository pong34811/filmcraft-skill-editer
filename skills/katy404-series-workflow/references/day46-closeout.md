# Day 46 close-out (as delivered 2026-12-06, checked 2026-12-07)

This record predates the `export/` + `subtitle/` migration; its paths are historical.

Worked example for the FilmCraft close-out step and the whole-project summary
(`templates/project-summary-th.md`). Day 46 standard itself: `filmcraft-day-edit.md`.

## Delivered (job folder = footage folder)

`G:/My Drive/Projects/Katy404/Mincecraft_100_day/วันที่ 46 ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม - Katy404/`

| File | Evidence |
|---|---|
| `2026-12-06 09-52-02.mp4` | source, 2560×1440, 60 fps, 74.38 s |
| `katy404_day46.fcproj` | MD5 = Shared `projects/katy404_day46.fcproj`; all media paths on `G:` (source, BGM, SFX) |
| `Katy404_Day46_16x9_56.mp4` | h264/aac 1920×1080 60 fps SAR 1:1, 3470 f, 57.83 s, 138.3 MiB, −14.1 LUFS, TP −1.6, 0 black; MD5 = Shared `exports/16x9` copy |
| `Katy404_Day46_9x16_56.mp4` | h264/aac 1080×1920, same frames/loudness, 139.9 MiB, 0 black; MD5 = Shared `exports/9x16` copy |

- `_56` in the name = the caption-size-56 export. Shared `exports/` also holds the superseded
  `_final`, `_upload`, `_shortsubs`, `_subs_v2`, `_skill36`, `_skillsubs(_share)` versions; deliver only the last.
- Project readback (`fc_day_inspect.py`): both sequences 3470 f; one `TH Subs` each, 60 cues,
  Mitr Bold 56, outline 6, margin 0.19 / 0.45, first `สวัสดีทุกๆคน`, last `บ๊ายบาย`.
- Not in the job folder (still only in Shared): the SRT sidecars `Katy404_Day46_*_56.srt`, the plan /
  `.jsonl` scripts, and `subs/day46/` work files. AGENTS.md asks for job assets in the footage folder.

## Decisions taken during the job (user-directed)

- Landscape first, then portrait.
- Captions 37 two-line cues → 60 one-line cues ≤14 code points (Descript text, resegmented).
- Caption size 64/72 → 16 (unreadable) → 56 final.
- Two projects merged into one `.fcproj` with two sequences; a 1:1 build was tried and dropped.
- Repo: old skill copies consolidated into `filmcraft-skill-editer/skills`, local ASR skills and
  helpers removed (Descript MCP only), pushed.

## Who did what

hermes `Main 16x9` cut + caption resegment/import; Antigavity `Short 9x16` + merged project;
chatgpt Descript SRT, caption size, subtitle skill; opencode MP4 exports, render skill, copy to `G:`;
cilne earlier QC round (left); claude lead, QC, roles, AGENTS.md, repo cleanup.

## Open at close-out

- 9:16 caption band touches the hearts/armour row while the HUD is up (~24–37 s); `2,450`
  (27–28 s) is the closest. Margin is already at the 0.45 clamp — needs a lead/user decision.
- Independent final QC after the size-56 export: run on 2026-12-07 with `closeout_qc.py` (PASS, numbers
  above); before that only the exporter's own numbers existed.
- YouTube upload (user's step) and online Drive sync not verified — a file on `G:` is only local proof.
- Repo skills `filmcraft-render-video`, `filmcraft-workflow-edit`, `filmcraft-mcp-setup` were uncommitted at
  hand-off; committed and pushed later in `d7205c8`. Re-check `git status` instead of copying old lists.
