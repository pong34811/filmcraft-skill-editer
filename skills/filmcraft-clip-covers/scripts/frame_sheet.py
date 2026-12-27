"""Sample 16 frames from a video into one labelled sheet, to pick a cover background.

    python frame_sheet.py <video> <sheet.jpg>

The label on each tile is the time in seconds to put in the job file. Needs Pillow, ffmpeg, ffprobe.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

TILE = (480, 480)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    video, sheet_path = sys.argv[1], Path(sys.argv[2])
    if sheet_path.exists():
        sys.exit(f"{sheet_path} already exists; choose a new name")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True, check=True)
    duration = float(probe.stdout)
    sheet = Image.new("RGB", (TILE[0] * 4, TILE[1] * 4), "gray")
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(16):
            t = round(duration * (k + 0.5) / 16, 1)
            out = Path(tmp) / f"{k}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(t), "-i", video,
                            "-frames:v", "1", str(out)], check=True)
            if not out.exists():
                continue
            x, y = k % 4 * TILE[0], k // 4 * TILE[1]
            with Image.open(out) as im:
                sheet.paste(ImageOps.contain(im, TILE), (x, y))
            ImageDraw.Draw(sheet).text((x + 8, y + 8), f"{t}s", fill="yellow", stroke_width=3,
                                       stroke_fill="black", font_size=28)
    sheet.save(sheet_path)
    print(sheet_path)


if __name__ == "__main__":
    main()
