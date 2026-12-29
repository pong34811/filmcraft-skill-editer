# Importing an SRT into FilmCraft (v0.21.0)

Verified on filmcraft-cli / filmcraft.exe 0.21.0, Windows 11, sandbox projects.

## Routes

| Situation | Route | Command |
|---|---|---|
| `.fcproj` not open in any app | headless | `uv run --no-sync python scripts/import_srt_filmcraft.py --project P --srt S --format 16x9` |
| App open with `--control` + token | live bridge | `uv run --no-sync python scripts/import_srt_filmcraft.py --live [--port 9876] --srt S --format 16x9 [--sequence id]` |
| App open by double-click (no control port) | blocked | user saves + closes, then `uv run --no-sync python scripts/filmcraft_control.py launch --project P` |
| GUI only | none | v0.21.0 has no menu item for `captions.import` (`menu: []`) |

`uv run --no-sync python scripts/filmcraft_control.py status [--port N]` shows running `filmcraft.exe` command lines, whether the port listens, and which project the bridge sees.

## Live control channel

- App side: `filmcraft.exe --control <port> <project.fcproj>` with env `FILMCRAFT_CONTROL_TOKEN` = 64 random hex chars. No token → the control server stays disabled (port never opens).
- CLI side: `filmcraft-cli --bridge 127.0.0.1:<port> exec|run|inspect ...` with the same env token. Wrong token → `app: control authentication failed; closing the connection`.
- Right after launch: `app: FilmCraft is still starting; send the request again` for a few seconds; retry.
- Do not pass `--project` with `--bridge`; the bridge targets the app's open project and active sequence.
- Edits land in the app's undo stack and show in the timeline immediately; `inspect project` reports `dirty: true` until `exec file.save` (returns `{"path","bytes","backup"}`).
- `filmcraft_control.py` stores the token at `%LOCALAPPDATA%\hermes\filmcraft-control-token` and reuses it, so later `import_srt_filmcraft.py --live` and `apply_subs_live.py` calls find it without env setup. They ignore `FILMCRAFT_CONTROL_TOKEN` in the environment.
- `launch` exits 2 when another `filmcraft.exe` without `--control` has the same project in its command line, or the port is busy. Two instances on one `.fcproj` overwrite each other on save.
- Test instances: `--data-dir <scratch>` and `--no-recover` keep auto-save/recovery away from the user's data; a different port (e.g. 9877) avoids clashing with a real session.

## Consent rules

- Never close, kill, or click into the user's FilmCraft window without asking; GUI clicks on their app were denied once.
- Never headless-`--save` a project the app has open: its in-memory copy wins on the next save.
- When blocked, hand off the SRT path and the two commands (close app → `launch` → `--live` import).

## filmcraft-mcp-server (v1.1.6) note

- `run_commands live=true` and `open_in_filmcraft` spawn the app with `--control 9876` and the CLI with `--bridge`, but the server never sets `FILMCRAFT_CONTROL_TOKEN`, so against 0.21.0 live mode cannot connect.
- Node child processes inherit the server's env, so adding `FILMCRAFT_CONTROL_TOKEN=<64 hex>` to that MCP server's env config should make both sides match (untested). Its headless `run_commands` with `captions.import` + `save_project_as` works like the headless route.

## Readback

- `exec captions.list` → track `name`, `language`, `style.font`, `captions[]`; count must equal the SRT `-->` count.
- Re-import creates a second track; the scripts refuse with exit 3 unless `--replace` (deletes the same-named track first).
