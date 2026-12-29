---
name: filmcraft-mcp-setup
description: Use when setting up FilmCraft MCP and control server.
version: 0.0.4
---

# FilmCraft MCP & Control Server Setup

## When to use
Use when installing or fixing `filmcraft-mcp-server`, `FILMCRAFT_CONTROL_TOKEN`, or `open_in_filmcraft` so agents can launch and control the live FilmCraft app window.

## Steps

1. Verify FilmCraft and MCP server files exist:

```powershell
Test-Path "C:\Program Files\FilmCraft\filmcraft.exe"
Test-Path "C:\Program Files\FilmCraft\filmcraft-cli.exe"
Test-Path "C:\Users\pc-server\tools\filmcraft-mcp-server\dist\bundle.cjs"
```

2. Ensure `%LOCALAPPDATA%\hermes\filmcraft-control-token` exists (64 hex chars), sync `FILMCRAFT_CONTROL_TOKEN` and `FILMCRAFT_CONTROL_PORT=9876` to Windows User Environment Variables, and broadcast `WM_SETTINGCHANGE`:

```powershell
$tokenFile = "$env:LOCALAPPDATA\hermes\filmcraft-control-token"
if (-not (Test-Path $tokenFile)) {
    New-Item -ItemType Directory -Force -Path (Split-Path $tokenFile) | Out-Null
    $bytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    ($bytes | ForEach-Object { $_.ToString("x2") }) -join "" | Set-Content -NoNewline $tokenFile
}
$token = (Get-Content $tokenFile -Raw).Trim()
[Environment]::SetEnvironmentVariable("FILMCRAFT_CONTROL_TOKEN", $token, "User")
[Environment]::SetEnvironmentVariable("FILMCRAFT_CONTROL_PORT", "9876", "User")

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class EnvBroadcast {
    [DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Auto)]
    public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint Msg, UIntPtr wParam, string lParam, uint fuFlags, uint uTimeout, out UIntPtr lpdwResult);
}
"@
$res = [UIntPtr]::Zero
[EnvBroadcast]::SendMessageTimeout([IntPtr]0xffff, 0x001A, [UIntPtr]::Zero, "Environment", 2, 5000, [ref]$res) | Out-Null
```

3. Open a **new** PowerShell window, so it has the variables from step 2, and register the MCP server in the user config of Claude Code, OpenCode and Hermes. Skip a program that already lists `filmcraft`, and back up its config first (`~\.claude.json`, `~\.config\opencode\opencode.json`, `%LOCALAPPDATA%\hermes\config.yaml`). Never write the token value into a config file:

```powershell
$server = "C:\Users\pc-server\tools\filmcraft-mcp-server\dist\bundle.cjs"

# Claude Code: without --scope user it is saved for the current folder only
claude mcp add filmcraft --scope user -- node $server

# OpenCode: without --global it is written to the project config
opencode mcp add filmcraft --global -- node $server

# Hermes: passes only a few safe variables to MCP servers, so forward these two; single quotes keep ${...} literal
"y" | hermes mcp add filmcraft --env 'FILMCRAFT_CONTROL_TOKEN=${FILMCRAFT_CONTROL_TOKEN}' 'FILMCRAFT_CONTROL_PORT=9876' --command node --args $server
```

4. **Restart the host/agent app** (OpenBot, Hermes, Claude, or IDE) so the running process loads the updated `FILMCRAFT_CONTROL_TOKEN` and `FILMCRAFT_CONTROL_PORT` from User Environment Variables. OpenCode also keeps a background server with the old variables: run `opencode service restart` in the new window.

5. Launch FilmCraft with `--control 9876` on a project:

```powershell
uv run --no-sync python "Z:\github\filmcraft-skill-editer\skills\filmcraft-thai-subtitles\scripts\filmcraft_control.py" launch --project "C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\<project>.fcproj"
```

## Verify

1. Check that each program connects:

```powershell
claude mcp get filmcraft     # "folder not trusted": run `claude` in that folder once and accept, then repeat
opencode mcp list            # "No MCP servers configured" or "pending" on the first call: repeat it
hermes mcp test filmcraft    # 11 tools with server 1.1.6
# must print True; never print the line itself, it could hold a real token
Select-String -Quiet -SimpleMatch 'FILMCRAFT_CONTROL_TOKEN: ${FILMCRAFT_CONTROL_TOKEN}' "$env:LOCALAPPDATA\hermes\config.yaml"
```

2. Check control server status and bridge connection using User Environment Variables:

```powershell
$env:FILMCRAFT_CONTROL_TOKEN = [Environment]::GetEnvironmentVariable("FILMCRAFT_CONTROL_TOKEN", "User")
$env:FILMCRAFT_CONTROL_PORT = [Environment]::GetEnvironmentVariable("FILMCRAFT_CONTROL_PORT", "User")
uv run --no-sync python "Z:\github\filmcraft-skill-editer\skills\filmcraft-thai-subtitles\scripts\filmcraft_control.py" status
& "C:\Program Files\FilmCraft\filmcraft-cli.exe" --bridge "127.0.0.1:9876" inspect project --compact
```

3. Confirm `status` shows `"listening": true` and `inspect project` exits `0` with the live project JSON.

## Pitfalls

- **"Connected" does not prove the token arrived:** Hermes without `--env`, or an OpenCode background server started before step 2, still lists every tool but cannot control the visible window.
- **`run_commands` with `project_path` edits in the visible window** and opens it when needed; pass `live:false` for a hidden run, and end the steps with `file.save`. It refuses when another project has unsaved changes. After rebuilding the server (`npm run build`), start a new agent session to load it.
- **Already-running agent hosts keep the old environment:** Setting User Environment Variables does not update running OpenBot/Hermes/IDE processes. Always restart the host app after setting `FILMCRAFT_CONTROL_TOKEN`, and tell the user in Thai to restart it if `ProcessToken` is empty.
- **Double-click launch has no control port:** If `filmcraft.exe` is open without `--control`, save and close it before running `filmcraft_control.py launch`.
- **Token mismatch:** Both `filmcraft.exe --control 9876` and `filmcraft-cli.exe --bridge 127.0.0.1:9876` (or `filmcraft-mcp-server`) must share the exact 64-hex `FILMCRAFT_CONTROL_TOKEN`.
