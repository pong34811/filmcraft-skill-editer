"""Create a new FilmCraft project headlessly, safely (never overwrites).

Usage:
  python new_filmcraft_project.py --project "C:/.../job.fcproj" \
      [--media "C:/.../a.mp4" ...] [--format both|16x9|9x16] [--fps 60] \
      [--script-out "C:/.../setup.jsonl"]

Steps: refuse if the .fcproj exists -> write setup .jsonl (bins, import,
sequences) -> run it with --save-as -> inspect and print a summary.
Exit 0 = created and verified; 3 = project already exists; 1 = CLI failure.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
FORMATS = {"16x9": ("Main 16x9", 1920, 1080), "9x16": ("Short 9x16", 1080, 1920)}


def cli(*args):
    r = subprocess.run([CLI, *args, "--compact"], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout, r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--media", nargs="*", default=[])
    ap.add_argument("--format", choices=["both", "16x9", "9x16"], default="both")
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--script-out")
    a = ap.parse_args()

    proj = Path(a.project).resolve()
    if proj.suffix.lower() != ".fcproj":
        sys.exit("project path must end in .fcproj")
    if proj.exists():
        print(f"EXISTS: {proj} -- open it with --project instead of creating a new one")
        sys.exit(3)
    for m in a.media:
        if not Path(m).is_file():
            sys.exit(f"media not found: {m}")
    proj.parent.mkdir(parents=True, exist_ok=True)

    lines = [{"id": "file.newBin", "params": {"name": "Footage"}}]
    if a.media:
        # first bin in a new project is id 1 (verified on filmcraft-cli 0.21.0)
        lines.append({"id": "file.import", "params": {"paths": [str(Path(m).resolve()) for m in a.media], "bin": 1}})
    fmts = ["16x9", "9x16"] if a.format == "both" else [a.format]
    for f in fmts:
        name, w, h = FORMATS[f]
        lines.append({"id": "file.newSequence", "params": {"name": name, "width": w, "height": h, "fps": a.fps}})

    script = Path(a.script_out) if a.script_out else proj.with_name(proj.stem + "_setup.jsonl")
    text = "\n".join(json.dumps(l, ensure_ascii=False) for l in lines)
    script.write_text("# FilmCraft new-project setup\n" + text + "\n", encoding="utf-8")

    rc, out, err = cli("run", str(script), "--save-as", str(proj))
    print(out.strip())
    if rc != 0 or not proj.exists():
        print(err.strip(), file=sys.stderr)
        sys.exit(1)

    rc, out, err = cli("inspect", "project", "--project", str(proj))
    tree = json.loads(out)
    kids = tree["root"]["children"]
    print(f"\nPROJECT {tree['path']}  name={tree['name']}  items={len(kids)}  setup={script}")
    for k in kids:
        print(f"  [{k.get('type', 'Bin')}] id={k.get('item', k.get('id'))} {k['name']}"
              + (f" ({len(k['children'])} in bin)" if "children" in k else ""))
    seqs = [k for k in kids if k.get("type") == "Sequence"]
    if len(seqs) != len(fmts):
        print("FAIL: sequence count mismatch", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
