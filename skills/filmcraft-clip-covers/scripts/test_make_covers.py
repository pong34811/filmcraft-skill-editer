"""Run the example job from SKILL.md on synthetic media: python test_make_covers.py <font.ttf>"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def run(job_path):
    return subprocess.run([sys.executable, str(HERE / "make_covers.py"), str(job_path)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def main(font):
    skill = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
    job = json.loads(re.search(r"```json\n(.*?)```", skill, re.S).group(1))
    job["font"] = str(Path(font).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for folder in ("refs", "footage", "cards", "export"):
            (root / folder).mkdir()
        who = Image.new("RGBA", (800, 800))
        who.paste((255, 160, 40, 255), (100, 50, 700, 800))
        who.save(root / job["character"])
        Image.new("RGB", (720, 560), "white").save(root / job["clips"][0]["card"])
        video = root / job["clips"][0]["background"]["video"]
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=green:s=1920x1080:d=40:r=1",
                        str(video)], check=True)
        for ratio in ("16x9", "9x16"):
            (root / job["clips"][0][ratio]["clip"]).write_bytes(b"clip")
        path = root / "covers.json"
        path.write_text(json.dumps(job), encoding="utf-8")

        first, second = run(path), run(path)
        assert first.returncode == 0 and second.returncode == 0, first.stderr + second.stderr
        for ratio, size in (("16x9", (1920, 1080)), ("9x16", (1080, 1920))):
            for suffix in ("_cover.jpg", "_cover_v2.jpg"):  # second run must not overwrite
                with Image.open(root / "export" / f"clip01_{ratio}{suffix}") as im:
                    assert im.size == size

        del job["clips"][0]["9x16"]["privacy_checked"]
        path.write_text(json.dumps(job), encoding="utf-8")
        refused = run(path)
        assert refused.returncode != 0 and "privacy_checked" in refused.stderr, refused.stderr
        assert len(list((root / "export").glob("*.jpg"))) == 4, "a refused job must write nothing"
    print("OK")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
