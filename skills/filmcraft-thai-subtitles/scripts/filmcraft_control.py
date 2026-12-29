"""Start (or check) the FilmCraft desktop app with its authenticated control channel.

FilmCraft 0.21.0 only drives a running app when it was launched with
`--control PORT` AND env FILMCRAFT_CONTROL_TOKEN (64 hex chars); filmcraft-cli
must send the same token with `--bridge 127.0.0.1:PORT`. A plain double-click
launch has no control port, so it cannot be scripted.

Usage:
  python filmcraft_control.py status [--port 9876]
  python filmcraft_control.py launch --project "C:/.../job.fcproj" [--port 9876]

`launch` shows the project in the controlled app, starting it when needed. It refuses
while FilmCraft is open without a control port, or has unsaved changes in another
project (file.open would silently drop them). The token is
kept in %LOCALAPPDATA%/hermes/filmcraft-control-token (created once, reused).
Exit 0 ok, 2 blocked (see message), 1 failure.
Other skill scripts import show(), live_cli() and ask() to edit in the visible window.
"""
import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

APP = os.environ.get("FILMCRAFT_APP", r"C:\Program Files\FilmCraft\filmcraft.exe")
CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
PORT = int(os.environ.get("FILMCRAFT_CONTROL_PORT", 9876))
TOKEN_FILE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "hermes" / "filmcraft-control-token"


def token():
    if not TOKEN_FILE.is_file():
        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_FILE.write_text(secrets.token_hex(32))
    return TOKEN_FILE.read_text().strip()


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.8)
        return s.connect_ex(("127.0.0.1", port)) == 0


def running_apps():
    ps = ("Get-CimInstance Win32_Process -Filter \"name='filmcraft.exe'\" | "
          "Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip()
    if not out:
        return []
    data = json.loads(out)
    return data if isinstance(data, list) else [data]


def bridge(port, *args):
    env = dict(os.environ, FILMCRAFT_CONTROL_TOKEN=token())
    return subprocess.run([CLI, "--bridge", f"127.0.0.1:{port}", *args, "--compact"],
                          capture_output=True, text=True, encoding="utf-8", env=env)


def explain(r):
    """Readable reason for a failed bridge call."""
    text = r.stderr.strip() or r.stdout.strip()
    if "authentication" in text.lower():
        return ("FilmCraft refused the control token: the window was opened with a different one. Save and close "
                "FilmCraft, then open the project with: filmcraft_control.py launch --project <p>")
    return text[-2000:] or f"filmcraft-cli exit {r.returncode}"


def ask(port, *args):
    """stdout of a bridge call; stops the script with a readable reason when it fails."""
    r = bridge(port, *args)
    if r.returncode:
        sys.exit(f"FAIL {' '.join(args[:2])}: {explain(r)}")
    return r.stdout


def same(a, b):
    return bool(a) and os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def show(project, port=PORT):
    """Show project in the controlled app. Returns None when it is open, else why not."""
    proj = str(Path(project).resolve())
    if port_open(port):
        r = bridge(port, "inspect", "project")
        if r.returncode:
            return f"port {port}: {explain(r)}"
        cur = json.loads(r.stdout)
        if same(cur.get("path"), proj):
            return None
        if cur.get("dirty"):
            return f"FilmCraft has unsaved changes in {cur.get('path') or 'an untitled project'}. Save it first."
        r = bridge(port, "exec", "file.open", json.dumps({"path": proj}, ensure_ascii=False))
        return r.stderr.strip() or "file.open failed" if r.returncode else None
    if running_apps():
        return "FilmCraft is open without --control. Save and close it, then try again."
    env = dict(os.environ, FILMCRAFT_CONTROL_TOKEN=token())
    subprocess.Popen([APP, "--control", str(port), proj], env=env,
                     creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
    deadline = time.time() + 60
    while time.time() < deadline:
        time.sleep(1)
        if port_open(port):
            r = bridge(port, "inspect", "project")  # errors until the project loads
            if r.returncode == 0 and same(json.loads(r.stdout).get("path"), proj):
                return None
    return f"app did not show the project on port {port} within 60 s"


def live_cli(args, port=PORT):
    """Run filmcraft-cli args written for `--project P [--save]` in the open app instead."""
    args = [a for a in args if a != "--compact"]
    i = args.index("--project")
    project = args[i + 1]
    del args[i:i + 2]
    save = "--save" in args
    if save:
        args.remove("--save")
    r = bridge(port, "inspect", "project")
    if r.returncode:
        return r
    # another agent may have switched the shared window since the last command
    if not same(json.loads(r.stdout).get("path"), project):
        return subprocess.CompletedProcess(args, 1, "", f"FilmCraft no longer shows {project}")
    r = bridge(port, *args)
    if save and r.returncode == 0:
        s = bridge(port, "exec", "file.save")
        if s.returncode:
            return s
    return r


def status(port):
    apps = running_apps()
    info = {"port": port, "listening": port_open(port),
            "apps": [{"pid": a["ProcessId"], "cmd": a["CommandLine"]} for a in apps]}
    if info["listening"]:
        r = bridge(port, "inspect", "project")
        info["bridge"] = (json.loads(r.stdout)["path"] if r.returncode == 0 else explain(r))
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["status", "launch"])
    ap.add_argument("--project")
    ap.add_argument("--port", type=int, default=PORT)
    a = ap.parse_args()
    if a.action == "status":
        print(json.dumps(status(a.port), ensure_ascii=False, indent=1))
        return
    if not a.project or not Path(a.project).is_file():
        sys.exit("launch needs an existing --project .fcproj")
    why = show(a.project, a.port)
    if why:
        print(f"BLOCKED: {why}")
        sys.exit(2)
    print(json.dumps({"launched": True, "port": a.port, "project": str(Path(a.project).resolve())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
