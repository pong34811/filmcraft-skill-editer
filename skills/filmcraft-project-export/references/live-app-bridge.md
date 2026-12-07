# Driving the live FilmCraft app (0.21)

Use this when the user should see the edit happen in FilmCraft.

## Setup
1. The app and CLI need the same `FILMCRAFT_CONTROL_TOKEN` (64 hex chars). Without it, the bridge is refused (`os error 10061`) and the app does not listen on the port. If the env var is missing, generate one with `py -3.13 -c "import secrets;print(secrets.token_hex(32))"` and `setx FILMCRAFT_CONTROL_TOKEN <tok>`. Also export it in the current shell, because `setx` only affects new processes.
2. Start the app with the token in its environment: `powershell -NoProfile -Command "$env:FILMCRAFT_CONTROL_TOKEN='<tok>'; Start-Process 'C:\Program Files\FilmCraft\filmcraft.exe' -ArgumentList '--control','9876'"`. Wait about 10 s, then check `netstat -ano | grep :9876` for LISTENING.
3. Open the project with a jsonl line `{"id":"file.open","params":{"path":"G:/.../job.fcproj"}}` and run `filmcraft-cli run <file> --bridge 127.0.0.1:9876 --compact`. A good result reports `ok:true` and `missingMedia:0`.
4. Send edits the same way and end each script with `{"id":"file.save","params":{}}`. Check the result with a window screenshot through computer-use `get_window_state` with `include_accessibility_tree:false` and `screenshot_out_file`.

## Pitfalls
- An app opened from its icon or with a `.fcproj` argument has no control port. Close it and start it again with `--control`, otherwise bridge commands cannot reach it.
- The jsonl format is `{"id":...,"params":...}`, not `cmd`/`args`.
- The MCP server's `open_in_filmcraft` / `run_commands live=true` read the token from their own process environment. After `setx`, they work only after the MCP host (OpenBot) restarts. Until then, use `filmcraft-cli --bridge` directly.
- In git-bash, `cmd //c start` and `tasklist //v` are not translated (MSYS conversion is off). Use `powershell -NoProfile -Command` for Start-Process and Get-Process.
- Do not use a long `Test-NetConnection` polling loop inside a single terminal call, because it can exceed the timeout. Sleep, then check `netstat` once.
