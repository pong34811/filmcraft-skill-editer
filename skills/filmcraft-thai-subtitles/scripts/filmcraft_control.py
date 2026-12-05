"""Start (or check) the FilmCraft desktop app with its authenticated control channel.

FilmCraft 0.21.0 only drives a running app when it was launched with
`--control PORT` AND env FILMCRAFT_CONTROL_TOKEN (64 hex chars); filmcraft-cli
must send the same token with `--bridge 127.0.0.1:PORT`. A plain double-click
launch has no control port, so it cannot be scripted.

Usage:
  python filmcraft_control.py status [--port 9876]
  python filmcraft_control.py launch --project "C:/.../job.fcproj" [--port 9876]

`launch` refuses while another filmcraft.exe has the same project open (save and
close it first: two instances on one .fcproj overwrite each other). The token is
kept in %LOCALAPPDATA%/hermes/filmcraft-control-token (created once, reused).
Exit 0 ok, 2 blocked (project already open / port busy), 1 failure.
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


def status(port):
    apps = running_apps()
    info = {"port": port, "listening": port_open(port),
            "apps": [{"pid": a["ProcessId"], "cmd": a["CommandLine"]} for a in apps]}
    if info["listening"]:
        r = bridge(port, "inspect", "project")
        info["bridge"] = (json.loads(r.stdout)["path"] if r.returncode == 0 else r.stderr.strip())
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["status", "launch"])
    ap.add_argument("--project")
    ap.add_argument("--port", type=int, default=int(os.environ.get("FILMCRAFT_CONTROL_PORT", 9876)))
    a = ap.parse_args()
    if a.action == "status":
        print(json.dumps(status(a.port), ensure_ascii=False, indent=1))
        return
    if not a.project or not Path(a.project).is_file():
        sys.exit("launch needs an existing --project .fcproj")
    proj = str(Path(a.project).resolve())
    for app in running_apps():
        cmd = (app["CommandLine"] or "").replace("/", "\\").lower()
        if proj.replace("/", "\\").lower() in cmd and "--control" not in cmd:
            print(f"BLOCKED: pid {app['ProcessId']} has this project open without --control. "
                  "Save and close it in FilmCraft, then run launch again.")
            sys.exit(2)
    if port_open(a.port):
        print(json.dumps(status(a.port), ensure_ascii=False))
        print(f"BLOCKED: port {a.port} already in use (see status above).")
        sys.exit(2)
    env = dict(os.environ, FILMCRAFT_CONTROL_TOKEN=token())
    subprocess.Popen([APP, "--control", str(a.port), proj], env=env,
                     creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
    deadline = time.time() + 60
    while time.time() < deadline:
        time.sleep(1)
        if port_open(a.port):
            r = bridge(a.port, "inspect", "project")
            if r.returncode == 0:  # "still starting" errors until the project loads
                print(json.dumps({"launched": True, "port": a.port,
                                  "project": json.loads(r.stdout)["path"]}, ensure_ascii=False))
                return
    sys.exit(f"app did not answer on port {a.port} within 60 s")


if __name__ == "__main__":
    main()
