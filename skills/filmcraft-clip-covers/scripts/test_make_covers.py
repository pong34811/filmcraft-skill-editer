"""Run the example jobs from SKILL.md on synthetic media: python test_make_covers.py <font.ttf>"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def run(job_path, *options):
    return subprocess.run([sys.executable, str(HERE / "make_covers.py"), str(job_path), *options],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def near(image, xy, color, tolerance=12):
    return all(abs(a - b) <= tolerance for a, b in zip(image.getpixel(xy), color))


def changed(job, **clip):
    """Copy of job with keys of its first clip replaced (None removes the key)."""
    job = json.loads(json.dumps(job))
    job["clips"][0].update(clip)
    job["clips"][0] = {k: v for k, v in job["clips"][0].items() if v is not None}
    return job


def render(root, job, name):
    """Render job into its own folder and return {ratio: image}."""
    path, out = root / f"{name}.json", root / name
    path.write_text(json.dumps(job), encoding="utf-8")
    result = run(path, "--out-dir", str(out))
    assert result.returncode == 0, result.stderr
    images = {}
    for ratio in ("16x9", "9x16"):
        with Image.open(out / f"clip01_{ratio}_cover.jpg") as im:
            images[ratio] = im.convert("RGB")
    return images


def assert_refused(root, job, word):
    path, out = root / "refused.json", root / "refused"
    path.write_text(json.dumps(job), encoding="utf-8")
    result = run(path, "--out-dir", str(out))
    assert result.returncode != 0 and "ERROR" in result.stderr and word in result.stderr, result.stderr
    assert not list(out.glob("*.jpg")), "a refused job must write nothing"


def check_label_style(root, classic_job, job):
    """`classic_job` is the first example (its media is in root), `job` the label example."""
    plain = render(root, classic_job, "plain")
    named = render(root, {**classic_job, "style": "classic"}, "named")
    for ratio in plain:
        assert plain[ratio].tobytes() == named[ratio].tobytes(), "classic must stay the default"

    yellow, red = (255, 214, 0), (233, 28, 45)
    images = render(root, job, "label")
    for ratio, size in (("16x9", (1920, 1080)), ("9x16", (1080, 1920))):
        im = images[ratio]
        assert im.size == size
        box = {}
        for color in (yellow, red):
            points = [(x, y) for y in range(0, size[1], 4) for x in range(0, size[0], 4) if near(im, (x, y), color)]
            assert len(points) > 100, f"{ratio}: label colour {color} missing"
            box[color] = (min(x for x, _ in points), max(x for x, _ in points), max(y for _, y in points))
        assert box[yellow][0] >= 20 and box[red][1] <= size[0] - 20, f"{ratio}: label leaves the frame"
        assert box[red][1] > box[yellow][1] and box[red][2] > box[yellow][2], f"{ratio}: shadow falls right and down"

    # another channel can recolour it, and one clip may differ from the rest of the job
    green = render(root, {**job, "style_options": {"label_color": "#00C853"}}, "green")["16x9"]
    grid = [(x, y) for y in range(0, 1080, 8) for x in range(0, 900, 8)]
    assert not any(near(green, xy, yellow) for xy in grid)
    assert any(near(green, xy, (0, 200, 83)) for xy in grid)
    one = render(root, changed(classic_job, style="label", card=None), "one_clip")["16x9"]
    assert any(near(one, xy, yellow) for xy in grid)

    assert_refused(root, {**job, "style": "lable"}, "lable")
    assert_refused(root, {**job, "style_options": {"label_colour": "#FFFFFF"}}, "label_colour")
    assert_refused(root, {**job, "style_options": {"9x16": {"max_fnt": 1}}}, "max_fnt")
    assert_refused(root, changed(job, card=classic_job["clips"][0]["card"]), "card")
    unchecked = {k: v for k, v in job["clips"][0]["9x16"].items() if k != "privacy_checked"}
    assert_refused(root, changed(job, **{"9x16": unchecked}), "privacy_checked")


def main(font):
    skill = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
    job, label = (json.loads(block) for block in re.findall(r"```json\n(.*?)```", skill, re.S))
    label["font"] = str(Path(font).resolve())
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
        check_label_style(root, job, label)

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
