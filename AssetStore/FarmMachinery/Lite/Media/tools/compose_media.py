"""Store media of Farm Machinery Lite (REQUIREMENTS STORE-12…14) from the Unity renders in ../raw_v2.

    python compose_media.py                 # images -> ../final_v2, manifest, contact sheet
    python compose_media.py video <frames>  # frames of FarmMachineryMedia.RenderSegment -> V1_Mechanisms.mp4 + upload copy

Text is added only to the icon (series corner badge "3D" and a "LITE" plate, owner decision 2026-12-03), the card, the
cover, the first two seconds of the video (title and a short tagline) and the two LOD images (triangle counts).
Everything else is copied or resized. No generative tools.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

MEDIA = Path(__file__).resolve().parent.parent
RAW, FINAL, ALT = MEDIA / "raw_v2", MEDIA / "final_v2", MEDIA / "alt"
FONT = MEDIA.parent.parent / "Media" / "layout" / "fonts" / "Montserrat.ttf"

UPLOAD_BYTES = 8_800_000
TITLE = "Farm Machinery Lite"
TAGLINE = "Hitch up and get to work"
CREAM, SHADOW = (255, 247, 226), (24, 28, 34)
RED, WHITE = (200, 71, 59), (255, 255, 255)   # series badge colour (Media/layout/build_media.py)

SCREENSHOTS = [
    "05_FieldWork", "06_Articulated", "07_Cab", "08_PloughTurnover", "09_Tipping", "10_Spraying", "11_Mowing",
    "12_DiscHarrow", "13_Seeder", "14_Trailers", "15_Implements", "16_Fleet", "18_Colours", "19_Catalog",
]
# triangles of the two LOD levels as rendered (LODGroup renderers, cab glass included in both)
LODS = {"20_LOD_CabTractor": ("8,264", "3,496"), "21_LOD_LargeTractor": ("10,564", "5,472")}


def font(size, weight="Bold"):
    face = ImageFont.truetype(str(FONT), size)
    face.set_variation_by_name(weight)
    return face


def text(image, xy, value, face, anchor="mm", fill=CREAM):
    """text with a soft dark shadow so that it reads on sky and field without a plate"""
    shadow = Image.new("L", image.size, 0)
    ImageDraw.Draw(shadow).text(xy, value, font=face, anchor=anchor, fill=255, stroke_width=max(1, face.size // 18), stroke_fill=255)
    shadow = shadow.filter(ImageFilter.GaussianBlur(face.size / 7))
    image.paste(Image.new("RGB", image.size, SHADOW), (0, 0), shadow.point(lambda v: min(255, int(v * 0.85))))
    ImageDraw.Draw(image).text(xy, value, font=face, anchor=anchor, fill=fill)


def titled(source, tagline, title_share, y_share):
    image = Image.open(RAW / source).convert("RGB")
    w, h = image.size
    size = int(w * title_share)
    text(image, (w / 2, h * y_share), TITLE, font(size, "ExtraBold"))
    if tagline:
        text(image, (w / 2, h * y_share + size * 0.95), tagline, font(int(size * 0.46), "SemiBold"))
    return image


def icon():
    image = Image.open(RAW / "01_Icon.png").convert("RGB")
    background = Image.new("RGB", image.size, image.getpixel((4, 4)))
    box = ImageChops.difference(image, background).convert("L").point(lambda v: 255 if v > 10 else 0).getbbox()
    # a little room to the top left for the two badges: the tractor sits right of and below the centre
    side = int(max(box[2] - box[0], box[3] - box[1]) * 1.20)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    canvas = Image.new("RGB", (side, side), image.getpixel((4, 4)))
    canvas.paste(image, (int(side * 0.540) - cx, int(side * 0.545) - cy))
    canvas = ImageEnhance.Brightness(canvas).enhance(1.06)
    return badges(canvas.resize((1024, 1024), Image.LANCZOS))


def badges(image):
    """the corner badge of the series, red triangle with a white 3D, and the LITE plate under it"""
    draw = ImageDraw.Draw(image)
    draw.polygon(((0, 0), (310, 0), (0, 310)), fill=RED)
    draw.text((104, 88), "3D", font=font(112, "Black"), anchor="mm", fill=WHITE)
    draw.rectangle((38, 328, 282, 424), fill=RED)
    draw.text((160, 376), "LITE", font=font(74, "Black"), anchor="mm", fill=WHITE)
    return image


def compose():
    FINAL.mkdir(exist_ok=True)
    manifest = []

    def save(image, name, source, processing):
        image.save(FINAL / name, optimize=True)
        manifest.append({"file": name, "size": list(image.size), "render": source, "processing": processing})

    big = icon()
    save(big, "01_Icon_1024.png", "01_Icon.png (Demo_Catalog_Lite, Edit Mode)", "cropped to the tractor, brightness +6 %, resized, 3D corner badge and LITE plate")
    save(big.resize((160, 160), Image.LANCZOS), "01_Icon_160x160.png", "01_Icon.png", "as 1024, resized")

    card = titled("02_Card.png", None, 0.072, 0.13)
    save(card, "02_Card_1260x840.png", "02_Card.png (Demo_Playground, Play Mode)", "title")
    save(card.resize((420, 280), Image.LANCZOS), "02_Card_420x280.png", "02_Card.png", "title, resized")
    save(titled("03_Cover.png", TAGLINE, 0.062, 0.12), "03_Cover_1950x1300.png", "03_Cover.png (Demo_Playground)", "title and tagline")
    save(Image.open(RAW / "04_Social.png").convert("RGB"), "04_Social_1200x630.png", "04_Social.png (Demo_Playground)", "none")

    for name in SCREENSHOTS:
        scene = "Demo_Catalog_Lite, Edit Mode" if name[:2] in ("18", "19") else "Demo_Playground, Play Mode"
        save(Image.open(RAW / f"{name}.png").convert("RGB"), f"{name}.png", f"{name}.png ({scene})", "none")

    for name, (high, low) in LODS.items():
        image = Image.open(RAW / f"{name}.png").convert("RGB")
        w, h = image.size
        face = font(54, "SemiBold")
        draw = ImageDraw.Draw(image)
        draw.text((w * 0.28, h * 0.86), f"LOD0 · {high} triangles", font=face, anchor="mm", fill=SHADOW)
        draw.text((w * 0.72, h * 0.86), f"LOD1 · {low} triangles", font=face, anchor="mm", fill=SHADOW)
        save(image, f"{name}.png", f"{name}.png (Demo_Catalog_Lite, Edit Mode)", "triangle count labels")

    (MEDIA / "media-manifest_v2.json").write_text(json.dumps(
        {"rendered_with": "Assets/Editor/FarmMachinery/FarmMachineryMedia.cs, Unity 6000.3.10f1 URP", "files": manifest},
        indent=2, ensure_ascii=False), encoding="utf-8")
    contact([FINAL / m["file"] for m in manifest])
    print(len(manifest), "images")


def contact(files):
    width, height, columns = 600, 400, 4
    sheet = Image.new("RGB", (width * columns, height * ((len(files) + columns - 1) // columns)), (32, 34, 38))
    for i, path in enumerate(files):
        image = Image.open(path).convert("RGB")
        image.thumbnail((width - 8, height - 26))
        x, y = (i % columns) * width, (i // columns) * height
        sheet.paste(image, (x + 4, y + 22))
        ImageDraw.Draw(sheet).text((x + 6, y + 5), path.name, fill=(230, 230, 230))
    sheet.save(MEDIA / "FINAL_CONTACT_SHEET_v2.jpg", quality=88)


def upload_copy(master, seconds):
    """The copy for the Publisher Portal. Uploads of 20 MB and more ended in "Upload failed" at 99 %, 8.8 MB went through
    in 1080p and 720p (2026-12-03), so the copy is encoded in two passes to stay under 9 MB. The master keeps the full
    range of the JPEG frames (yuvj420p); web players expect TV range."""
    target = ALT / "V1_Mechanisms_upload.mp4"
    video_rate = str(int(UPLOAD_BYTES * 8 / seconds - 64000))
    picture = ["-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
               "-c:v", "libx264", "-preset", "veryslow", "-b:v", video_rate, "-profile:v", "high", "-level", "4.0",
               "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    source = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(master)]
    with tempfile.TemporaryDirectory() as work:
        log = ["-passlogfile", str(Path(work) / "pass")]
        subprocess.run([*source, *picture, "-pass", "1", *log, "-an", "-f", "null", "-"], check=True)
        subprocess.run([*source, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", *picture, "-pass", "2", *log,
                        "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", str(target)], check=True)
    if target.stat().st_size > 9_000_000:
        raise SystemExit(f"{target.name} is {target.stat().st_size} bytes, over the 9 MB that the portal is known to take")


def video(frames):
    frames = Path(frames)
    count = len(list(frames.glob("f*.jpg")))
    FINAL.mkdir(exist_ok=True)
    ALT.mkdir(exist_ok=True)
    title = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    layer = Image.new("L", title.size, 0)
    draw = ImageDraw.Draw(layer)
    draw.text((960, 150), TITLE, font=font(104, "ExtraBold"), anchor="mm", fill=255, stroke_width=6, stroke_fill=255)
    draw.text((960, 252), TAGLINE, font=font(48, "SemiBold"), anchor="mm", fill=255, stroke_width=4, stroke_fill=255)
    title.paste((*SHADOW, 255), (0, 0), layer.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.8)))
    draw = ImageDraw.Draw(title)
    draw.text((960, 150), TITLE, font=font(104, "ExtraBold"), anchor="mm", fill=(*CREAM, 255))
    draw.text((960, 252), TAGLINE, font=font(48, "SemiBold"), anchor="mm", fill=(*CREAM, 255))
    overlay = frames / "title.png"
    title.save(overlay)

    master = FINAL / "V1_Mechanisms.mp4"
    graph = "[1]fade=out:st=1.6:d=0.4:alpha=1[t];[0][t]overlay=enable='lt(t,2.0)':shortest=1,format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", str(frames / "f%05d.jpg"),
                    "-loop", "1", "-framerate", "30", "-i", str(overlay), "-filter_complex", graph,
                    "-frames:v", str(count), "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-movflags", "+faststart",
                    str(master)], check=True)
    upload_copy(master, count / 30)
    overlay.unlink()
    for path in (master, ALT / "V1_Mechanisms_upload.mp4"):
        print(path.name, round(path.stat().st_size / 1e6, 1), "MB", count / 30, "s")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "video":
        video(sys.argv[2])
    else:
        compose()
