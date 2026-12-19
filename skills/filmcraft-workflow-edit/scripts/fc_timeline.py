#!/usr/bin/env python3
"""Print a compact table of the active FilmCraft sequence (one row per clip).

Usage: python fc_timeline.py "<project.fcproj>"
Env FILMCRAFT_CLI overrides the CLI path. Stdlib only.
"""
import json
import os
import subprocess
import sys

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    out = subprocess.run(
        [CLI, "inspect", "sequence", "--project", sys.argv[1], "--compact"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if out.returncode != 0:
        print(out.stderr or out.stdout)
        return 1
    seq = json.loads(out.stdout)
    st = seq["settings"]
    fr = st["frame_rate"]
    fps = fr["num"] / fr["den"]
    print(f"sequence {seq['id']} '{seq['name']}' {st['width']}x{st['height']} @{fps:g}fps "
          f"duration {seq['durationFrames']}f = {seq['durationFrames'] / fps:.2f}s")
    for kind in ("video", "audio"):
        for track in seq.get(kind, []):
            for c in track.get("items", []):
                kf = []
                for e in c.get("effects", []):
                    for p, v in e.get("params", {}).items():
                        if v.get("keyframes"):
                            kf.append(f"{e['effect']}.{p}x{v['keyframes']}")
                name = c.get("name", "")
                print(f"  {track['name']:<9} clip {c['clip']:>4} item {str(c.get('item')):>4} "
                      f"{c['startFrame']:>6}-{c['endFrame']:<6}f "
                      f"src {c.get('sourceIn', 0) / 254016000000:7.2f}s "
                      f"spd {c.get('speed', 1):g} link {c.get('link')} {name} "
                      f"{' '.join(kf)}")
            for t in track.get("transitions", []):
                print(f"  {track['name']:<9} transition {json.dumps(t, ensure_ascii=False)[:160]}")
    cap = subprocess.run(
        [CLI, "exec", "captions.list", "--project", sys.argv[1], "--compact"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if cap.returncode == 0:
        for t in json.loads(cap.stdout or "{}").get("tracks", []):
            st = t.get("style") or {}
            print(f"  caption track {t.get('id')} {t.get('name')!r} cues={len(t.get('captions', []))} "
                  f"font={st.get('font')} size={st.get('size')} anchor={st.get('anchor')} "
                  f"margin={round(st.get('margin') or 0, 3)}")
    else:
        print(f"  captions.list failed: {(cap.stderr or cap.stdout).strip()}", file=sys.stderr)
    if seq.get("markers"):
        print(f"  markers: {len(seq['markers'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
