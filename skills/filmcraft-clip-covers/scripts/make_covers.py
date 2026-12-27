"""Make 16:9 (1920x1080) and 9:16 (1080x1920) covers from a job file.

    python make_covers.py <job.json> [--out-dir DIR]

Each cover is written beside its clip as <clip stem>_cover.jpg (never overwritten: _v2, _v3...).
--out-dir writes the covers somewhere else, for trial runs. Paths in the job file may be
absolute or relative to the job file. Needs Pillow with RAQM and ffmpeg on PATH.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, features

SIZES = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
BLACK = (0, 0, 0)
REDACT_FILL = (32, 22, 16)


class JobError(Exception):
    pass


def next_free(folder, stem):
    path, n = folder / f"{stem}_cover.jpg", 2
    while path.exists():
        path, n = folder / f"{stem}_cover_v{n}.jpg", n + 1
    return path


def grab_frame(video, seconds, folder):
    out = Path(folder) / "frame.png"
    out.unlink(missing_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(seconds), "-i", str(video),
                    "-frames:v", "1", str(out)], check=True)
    if not out.exists():
        raise JobError(f"no frame at {seconds}s in {video}")
    with Image.open(out) as im:
        return im.convert("RGB")


def background(frame, ratio, layout):
    """Redact in source pixels, crop to the cover's ratio, darken (never blur the picture)."""
    frame = frame.copy()
    for x, y, w, h in layout.get("redact", []):
        box = (max(x, 0), max(y, 0), min(x + w, frame.width), min(y + h, frame.height))
        if box[2] <= box[0] or box[3] <= box[1]:
            raise JobError(f"redact box outside the frame: {[x, y, w, h]}")
        frame.paste(REDACT_FILL, box)
    W, H = SIZES[ratio]
    x, y, w = layout["crop"]
    h = round(w * H / W)
    if x < 0 or y < 0 or x + w > frame.width or y + h > frame.height:
        raise JobError(f"{ratio} crop {[x, y, w]} (height {h}) leaves the {frame.width}x{frame.height} frame")
    bg = frame.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)
    bg = ImageEnhance.Brightness(bg).enhance(layout.get("brightness", 0.58))
    # extra shade on the text side only: from the left (16:9) or from the top (9:16)
    wide = W > H
    n, reach = (W, W * 0.65) if wide else (H, H * 0.5)
    ramp = Image.new("L", (n, 1) if wide else (1, n))
    ramp.putdata([round(170 * max(0, 1 - i / reach)) for i in range(n)])
    bg.paste(BLACK, (0, 0), ramp.resize((W, H)))
    return bg.convert("RGBA")


def line_image(text, font_path, size, color):
    font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
    stroke = max(6, round(size * 0.1))
    box = font.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(im).text((-box[0], -box[1]), text, font=font, fill=color,
                            stroke_width=stroke, stroke_fill=BLACK)
    return im.crop(im.getbbox())


def fit(text, font_path, size, color, max_w):
    im = line_image(text, font_path, size, color)
    if im.width > max_w:
        im = line_image(text, font_path, int(size * max_w / im.width), color)
    return im


def layer(size, image, x, y):
    full = Image.new("RGBA", size)
    full.paste(image, (x, y))
    return full


def shadowed(full, outline=False):
    """Soft drop shadow under a full-canvas layer, plus a white outline for the character."""
    alpha = full.getchannel("A")
    out = Image.new("RGBA", full.size)
    shadow = alpha.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.7))
    out.paste((0, 0, 0, 255), (10, 14), shadow.crop((0, 0, full.width - 10, full.height - 14)))
    if outline:
        ring = alpha.resize((full.width // 3, full.height // 3)).filter(ImageFilter.MaxFilter(7))
        out.paste((255, 255, 255, 255), (0, 0), ring.resize(full.size, Image.BILINEAR).point(lambda v: 255 * (v > 100)))
    out.alpha_composite(full)
    return out


def solid(full):
    return full.getchannel("A").point(lambda v: 255 * (v > 128))


def character(path, height):
    with Image.open(path) as src:
        im = src.convert("RGBA")
    alpha = im.getchannel("A")
    if alpha.getextrema()[0] > 0:
        raise JobError(f"{path} has no transparency; use a cut-out PNG of the reference character")
    im = im.crop(alpha.point(lambda v: 255 * (v > 20)).getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def compose(ratio, clip, frame, font_path, colors, resolve):
    layout = clip[ratio]
    if layout.get("privacy_checked") is not True:
        raise JobError(f"{ratio}: look at the frame for viewer names, QR codes and personal data, "
                       'crop or redact them, then set "privacy_checked": true')
    W, H = SIZES[ratio]
    wide = W > H
    canvas = background(frame, ratio, layout)

    # text block: hook lines (large) then the secondary line
    hook_size = (170 if len(clip["hook"]) > 1 else 160) if wide else 185
    sub_size, max_w, cx, y = (82, 860, 470, 45) if wide else (88, 980, W // 2, 120)
    lines = [fit(t, font_path, hook_size, colors[0], max_w) for t in clip["hook"]]
    lines.append(fit(clip["sub"], font_path, sub_size, colors[1], max_w * 0.92))
    text = Image.new("RGBA", (W, H))
    for im in lines:
        piece = layer((W, H), im, cx - im.width // 2, y)
        text.alpha_composite(piece)
        canvas.alpha_composite(shadowed(piece))
        y += im.height + 22

    height = layout.get("character_height", 1000 if wide else 810)
    who_im = character(resolve(clip["character"]), height)
    center = layout.get("character_x", 1470 if wide else W // 2)
    who = layer((W, H), who_im, center - who_im.width // 2, H - who_im.height)
    top = shadowed(who, outline=True)

    if clip.get("card"):
        with Image.open(resolve(clip["card"])) as src:
            card = src.convert("RGBA")
        # nothing may sit on the card (it carries the credit): shrink until it is clear
        taken = ImageChops.lighter(solid(text), solid(who).filter(ImageFilter.MaxFilter(21)))
        width = layout.get("card_width", 500 if wide else 460)
        while width >= 300:
            im = card.resize((width, round(card.height * width / card.width)), Image.LANCZOS)
            im = im.rotate(5, expand=True, resample=Image.BICUBIC)
            x = (330 if wide else W // 2) - im.width // 2
            cy = min(y + 8, H - 20 - im.height) if wide else max(y + 10, 600)
            piece = layer((W, H), im, x, cy)
            inside = 0 <= x and x + im.width <= W and 0 <= cy and cy + im.height <= H
            if inside and not ImageChops.multiply(solid(piece), taken).getbbox():
                break
            width -= 20
        else:
            raise JobError(f"{ratio}: the card cannot fit without being covered; "
                           "shorten the text or set a smaller character_height")
        canvas.alpha_composite(shadowed(piece))

    canvas.alpha_composite(top)
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--out-dir", type=Path, help="trial runs: write here instead of beside the clips")
    args = ap.parse_args()
    if not features.check("raqm"):
        sys.exit("Pillow lacks RAQM: Thai vowels and tone marks would be misplaced")
    job = json.loads(args.job.read_text(encoding="utf-8-sig"))
    base = args.job.resolve().parent

    def resolve(p):
        path = base / p  # an absolute p replaces base
        if not path.is_file():
            raise JobError(f"file not found: {path} (ask the user; do not guess another one)")
        return path

    colors = (job.get("hook_color", "#FF2626"), job.get("sub_color", "#FFFFFF"))
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
    try:
        font_path = str(resolve(job["font"]))
        with tempfile.TemporaryDirectory() as tmp:
            # render everything first so one bad entry leaves no half-finished batch
            done = []
            for i, item in enumerate(job["clips"]):
                clip = {**({"character": job["character"]} if "character" in job else {}), **item}
                frame = grab_frame(resolve(clip["background"]["video"]), clip["background"]["time"], tmp)
                for ratio in SIZES:
                    target = resolve(clip[ratio]["clip"])
                    image = compose(ratio, clip, frame, font_path, colors, resolve)
                    pending = Path(tmp) / f"{i}_{ratio}.jpg"
                    image.save(pending, quality=92, subsampling=0)
                    done.append((pending, args.out_dir or target.parent, target.stem))
            for pending, folder, stem in done:
                out = next_free(folder, stem)
                with open(out, "xb") as f:  # "x": fail rather than overwrite
                    f.write(pending.read_bytes())
                print(out)
    except (JobError, KeyError, subprocess.CalledProcessError) as e:
        sys.exit(f"ERROR: {'missing key ' if isinstance(e, KeyError) else ''}{e}")


if __name__ == "__main__":
    main()
