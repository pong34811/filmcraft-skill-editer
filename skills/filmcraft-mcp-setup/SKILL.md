---
name: filmcraft-mcp-setup
description: Use when setting up FilmCraft MCP and control server.
version: 0.0.2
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

3. Register the MCP server if not already configured (for Claude Code / CLI clients):

```powershell
claude mcp add filmcraft -- node "C:\Users\pc-server\tools\filmcraft-mcp-server\dist\bundle.cjs"
```

4. **Restart the host/agent app** (OpenBot, Hermes, Claude, or IDE) so the running process loads the updated `FILMCRAFT_CONTROL_TOKEN` and `FILMCRAFT_CONTROL_PORT` from User Environment Variables.

5. Launch FilmCraft with `--control 9876` on a project:

```powershell
uv run --no-sync python "C:\Users\pc-server\Desktop\filmcraft-skill-editer\skills\filmcraft-thai-subtitles\scripts\filmcraft_control.py" launch --project "C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\<project>.fcproj"
```

## Verify

1. Check control server status and bridge connection using User Environment Variables:

```powershell
$env:FILMCRAFT_CONTROL_TOKEN = [Environment]::GetEnvironmentVariable("FILMCRAFT_CONTROL_TOKEN", "User")
$env:FILMCRAFT_CONTROL_PORT = [Environment]::GetEnvironmentVariable("FILMCRAFT_CONTROL_PORT", "User")
uv run --no-sync python "C:\Users\pc-server\Desktop\filmcraft-skill-editer\skills\filmcraft-thai-subtitles\scripts\filmcraft_control.py" status
& "C:\Program Files\FilmCraft\filmcraft-cli.exe" --bridge "127.0.0.1:9876" inspect project --compact
```

2. Confirm `status` shows `"listening": true` and `inspect project` exits `0` with the live project JSON.

## Pitfalls

- **`run_commands` with `project_path` edits in the visible window** and opens it when needed; pass `live:false` for a hidden run, and end the steps with `file.save`. It refuses when another project has unsaved changes. After rebuilding the server (`npm run build`), start a new agent session to load it.
- **Already-running agent hosts keep the old environment:** Setting User Environment Variables does not update running OpenBot/Hermes/IDE processes. Always restart the host app after setting `FILMCRAFT_CONTROL_TOKEN`, and tell the user in Thai to restart it if `ProcessToken` is empty.
- **Double-click launch has no control port:** If `filmcraft.exe` is open without `--control`, save and close it before running `filmcraft_control.py launch`.
- **Token mismatch:** Both `filmcraft.exe --control 9876` and `filmcraft-cli.exe --bridge 127.0.0.1:9876` (or `filmcraft-mcp-server`) must share the exact 64-hex `FILMCRAFT_CONTROL_TOKEN`.
