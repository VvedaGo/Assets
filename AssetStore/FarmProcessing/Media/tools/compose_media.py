"""Builds the upload set from the clean Unity renders in Media/raw_v2 (see FarmProcessingMediaCapture / FarmProcessingShots.txt).

    python compose_media.py                 images, contact sheet and media-manifest_v2.json
    python compose_media.py video FRAMES    title on the first 2 s of the video frames, then ffmpeg -> Final_v2/V1_Mechanisms.mp4

The icon uses a warmer tone curve, radial fill, slight reframing and a 3D badge.
Other renders use resize, title plates on the card and cover, stacking and grids,
LOD0/LOD1 labels with triangle counts, and a title on the first two seconds of the video.
Needs Pillow and, for the video, ffmpeg on PATH.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(MEDIA, "..", "..", ".."))
RAW = os.path.join(MEDIA, "raw_v2")
OUT = os.path.join(MEDIA, "Final_v2")
FONT = os.path.join(HERE, "fonts", "Montserrat.ttf")          # SIL OFL 1.1, fonts/OFL.txt
PLATE, ACCENT, CREAM = (31, 50, 53), (200, 71, 59), (253, 240, 213)
GAP = (190, 196, 203)
TITLE, TAGLINE = "FARM PROCESSING", "LOW POLY WORKSHOPS"

# file, raw sources, kind, gallery text for the manifest (not drawn on the image)
SCREENSHOTS = [
    ("05_Workshop.png", ["S01_Workshop"], "copy", "Assembled workshop, general view"),
    ("06_ThreePresses.png", ["S02_Presses"], "copy", "Lever cheese press, basket juice press, auger oil press"),
    ("07_Detail_JuicePress.png", ["S03a_JuicePress"], "copy", "Basket juice press"),
    ("08_Detail_CheesePress.png", ["S03b_CheesePress"], "copy", "Lever cheese press with hanging weight"),
    ("09_Detail_OilPress.png", ["S03c_OilPress"], "copy", "Horizontal auger oil press"),
    ("10_JuiceCorner.png", ["S04_Juice"], "copy", "Juice area"),
    ("11_DairyCorner.png", ["S05_Dairy"], "copy", "Dairy area"),
    ("12_BakeryCorner.png", ["S06_Bakery"], "copy", "Bakery and milling area"),
    ("13_SmokeAndOil.png", ["S07_SmokeOil"], "copy", "Smoking, oil and honey area"),
    ("14_MovingParts_Presses.png", ["M2_Presses_a", "M2_Presses_b"], "stack", "The three presses in two positions of their clips (top / bottom)"),
    ("15_MovingParts_DoorsTrays.png", ["M1_DoorsTrays_a", "M1_DoorsTrays_b"], "stack", "Oven door, smoker door and rack, drying tray: closed (top) / open (bottom)"),
    ("16_LOD_JuicePress.png", ["L_lod0", "L_lod1", "L_lod0_wire", "L_lod1_wire"], "lod", "One station, same camera: LOD0 (left) and LOD1 (right), shaded and triangle edges"),
    ("17_Compositions.png", ["C_CMP_0%d" % i for i in range(1, 9)], "grid", "The 8 composition prefabs: dairy, juice, grain, jam and drying / bakery, seed oil, smokehouse, honey"),
    ("18_ModularPieces.png", ["S11_ModulesApart"], "copy", "Modular pieces"),
    ("19_ModularBay.png", ["S11_ModulesBay"], "copy", "A bay assembled from the modular pieces"),
    ("20_Catalog_Stations.png", ["S12_Stations"], "copy", "12 stations"),
    ("21_Catalog_Tools.png", ["S13_Tools"], "copy", "18 tools"),
    ("22_Catalog_Products.png", ["S14_Products"], "copy", "18 products"),
    ("23_Catalog_Furniture.png", ["S15_Furniture"], "copy", "12 furniture pieces"),
    ("24_Catalog_Modules.png", ["S16_Modules"], "copy", "12 modular pieces"),
    ("25_FullCollection.png", ["S17_FullCollection"], "copy", "72 items in one frame"),
    ("26_Materials.png", ["S18_Materials"], "copy", "All 44 palette textures and three stations"),
]


def raw(name):
    return Image.open(os.path.join(RAW, name + ".png")).convert("RGB")


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def fitted(draw, text, weight, width, size):
    while draw.textlength(text, font=font(size, weight)) > width:
        size -= 2
    return font(size, weight)


def plate(image, share, tagline=None, alpha=1.0):
    """Bottom title plate: dark band, thin accent line, title and an optional tagline."""
    w, h = image.size
    top = round(h * (1 - share))
    over = image.copy()
    d = ImageDraw.Draw(over)
    d.rectangle([0, top, w, h], fill=PLATE)
    line = max(3, round(h * 0.006))
    d.rectangle([0, top, w, top + line], fill=ACCENT)
    margin = round(w * 0.05)
    title = fitted(d, TITLE, "ExtraBold", w - 2 * margin, round((h - top) * (0.46 if tagline else 0.52)))
    box = d.textbbox((0, 0), TITLE, font=title)
    if tagline:
        small = font(round(title.size * 0.40), "SemiBold")
        sbox = d.textbbox((0, 0), tagline, font=small)
        gap = round(title.size * 0.22)
        total = (box[3] - box[1]) + gap + (sbox[3] - sbox[1])
        y = top + line + ((h - top - line) - total) // 2
        d.text((margin - box[0], y - box[1]), TITLE, font=title, fill=CREAM)
        d.text((margin - sbox[0], y + (box[3] - box[1]) + gap - sbox[1]), tagline, font=small, fill=CREAM)
    else:
        y = top + line + ((h - top - line) - (box[3] - box[1])) // 2
        d.text(((w - (box[2] - box[0])) // 2 - box[0], y - box[1]), TITLE, font=title, fill=CREAM)
    return over if alpha >= 1 else Image.blend(image, over, alpha)


def badge(image, text="3D"):
    """Series corner badge (top right), as on the earlier icons of the line. Owner's choice for the store icon."""
    over = image.copy()
    d = ImageDraw.Draw(over)
    w = over.size[0]
    right, top, bw, bh = round(w * 0.955), round(w * 0.045), round(w * 0.255), round(w * 0.19)
    d.rounded_rectangle([right - bw, top, right, top + bh], radius=round(w * 0.04), fill=ACCENT)
    f = font(round(bh * 0.70), "ExtraBold")
    box = d.textbbox((0, 0), text, font=f)
    d.text((right - bw + (bw - (box[2] - box[0])) // 2 - box[0], top + (bh - (box[3] - box[1])) // 2 - box[1]),
           text, font=f, fill=CREAM)
    return over


def icon_render(image):
    """Grade the opaque Unity render, including its original edges and cast shadow."""
    w, h = image.size
    scale = 1.01
    top = round(h * 0.027)

    # Extend the plain upper backdrop to make room below the corner badge.
    padded = ImageOps.expand(image, border=(0, top, 0, 0))
    padded.paste(image.crop((0, 0, w, 1)).resize((w, top)), (0, 0))
    inset = (w - w / scale) / 2
    reframed = padded.resize((w, h), Image.BILINEAR, box=(inset, 0, w - inset, h / scale))
    reframed = ImageEnhance.Color(reframed).enhance(1.12)

    # Blend two tone curves over the whole render so edges need no colour key.
    def curve(fill):
        lut = []
        for warmth, lift in zip((0.016, 0.005, -0.006), (0.070, 0.158, 0.143)):
            for level in range(256):
                value = level / 255
                midtone = 4 * value * (1 - value)
                graded = 0.985 * value + (0.034 + warmth) * midtone + (0.035 + fill * lift) * (1 - value) ** 2
                lut.append(round(255 * graded))
        return reframed.point(lut)

    # Smooth falloff from the upper centre towards the edge of an ellipse.
    field = Image.new("L", (256, 256))
    x_distances = [((x / 255 - 0.50) / 0.63) ** 2 for x in range(256)]
    weights = []
    for y in range(256):
        y_distance = ((y / 255 - 0.39) / 0.73) ** 2
        for x_distance in x_distances:
            distance = min(1, x_distance + y_distance)
            weights.append(round(255 * (1 - distance) ** 2 * (1 + 2 * distance)))
    field.putdata(weights)
    return Image.composite(curve(1), curve(0), field.resize((w, h), Image.BICUBIC))


def triangles():
    report = open(os.path.join(ROOT, ".work", "ImportReport_FarmProcessing.txt"), encoding="utf-8-sig").read()
    m = re.search(r"STA/FMS_Workshop_STA_05\s+tris (\d+)\s+parts \d+\s+LOD1 (\d+)", report)
    log = open(os.path.join(RAW, "capture_log.txt"), encoding="utf-8").read()
    measured = [int(re.search(r"LOD%d of Lod: \d+ meshes, (\d+) triangles" % i, log).group(1)) for i in (0, 1)]
    listed = [int(m.group(1)), int(m.group(2))]
    assert listed == measured, "ImportReport %s differs from the rendered meshes %s" % (listed, measured)
    return listed


def lod(sources):
    cells = [raw(s) for s in sources]
    w, h = cells[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), GAP)
    for i, c in enumerate(cells):
        sheet.paste(c, ((i % 2) * w, (i // 2) * h))
    d = ImageDraw.Draw(sheet)
    d.rectangle([w - 3, 0, w + 2, h * 2], fill=GAP)
    d.rectangle([0, h - 3, w * 2, h + 2], fill=GAP)
    f = font(44, "Bold")
    for i, count in enumerate(triangles()):
        text = "LOD%d  ·  %s tris" % (i, format(count, ","))
        x, y = i * w + 36, 40
        box = d.textbbox((x, y), text, font=f)
        d.rectangle([box[0] - 18, box[1] - 14, box[2] + 18, box[3] + 14], fill=PLATE)
        d.text((x, y), text, font=f, fill=CREAM)
    return sheet


def stack(sources):
    cells = [raw(s) for s in sources]
    w, h = cells[0].size
    sheet = Image.new("RGB", (w, h * len(cells) + 8 * (len(cells) - 1)), GAP)
    for i, c in enumerate(cells):
        sheet.paste(c, (0, i * (h + 8)))
    return sheet


def grid(sources, cols=4, cell=(600, 500), gap=6):
    rows = (len(sources) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell[0] + (cols - 1) * gap, rows * cell[1] + (rows - 1) * gap), (255, 255, 255))
    for i, s in enumerate(sources):
        sheet.paste(raw(s).resize(cell, Image.LANCZOS), ((i % cols) * (cell[0] + gap), (i // cols) * (cell[1] + gap)))
    return sheet


def shot_lines():
    result, scene = {}, ""
    for line in open(os.path.join(ROOT, "Assets", "Editor", "FarmProcessing", "FarmProcessingShots.txt"), encoding="utf-8"):
        t = line.split("#")[0].split()
        if not t:
            continue
        if t[0] == "scene":
            scene = t[1]
        elif t[0] in ("cam", "fit"):
            result[t[1]] = {"scene": scene, "shot": " ".join(t)}
    return result


def entry(name, sources, processing, note, shots):
    path = os.path.join(OUT, name)
    data = open(path, "rb").read()
    item = {"file": "Final_v2/" + name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "shows": note,
            "sources": [dict(raw="raw_v2/%s.png" % s, **shots.get(s, {})) for s in sources], "processing": processing}
    if name.endswith(".png"):
        item["size"] = list(Image.open(path).size)
    return item


def images():
    os.makedirs(OUT, exist_ok=True)
    shots, manifest = shot_lines(), []

    def add(name, image, sources, processing, note):
        image.save(os.path.join(OUT, name), optimize=True)
        manifest.append(entry(name, sources, processing, note, shots))

    os.makedirs(os.path.join(MEDIA, "alt"), exist_ok=True)
    icon = icon_render(raw("K1_Icon"))
    icon.resize((160, 160), Image.LANCZOS).save(os.path.join(MEDIA, "alt", "01_Icon_160x160_no_badge.png"), optimize=True)
    add("01_Icon_160x160.png", badge(icon).resize((160, 160), Image.LANCZOS), ["K1_Icon"],
        "warm tone curve with lifted shadows, radial fill across the render, saturation x1.12, "
        "scale x1.01 and 28 px downward shift at 1024, corner badge '3D', resize 1024 -> 160",
        "Icon: basket juice press")
    add("02_Card_420x280.png", plate(raw("K2_Card"), 0.255).resize((420, 280), Image.LANCZOS), ["K2_Card"],
        "title plate 'FARM PROCESSING' on the lower 25.5 % (plain floor), resize 1260x840 -> 420x280", "Card: the three presses")
    add("03_Cover_1950x1300.png", plate(raw("K3_Cover"), 0.205, TAGLINE), ["K3_Cover"],
        "title plate 'FARM PROCESSING' + tagline 'LOW POLY WORKSHOPS' on the lower 20.5 %; the render was made with the loose "
        "props in front of z 1.25 switched off to leave that floor free", "Cover: the workshop")
    add("04_Social_1200x630.png", raw("K4_Social"), ["K4_Social"], "none; no text", "Social: the workshop")
    for name, sources, kind, note in SCREENSHOTS:
        if kind == "copy":
            add(name, raw(sources[0]), sources, "none; no text", note)
        elif kind == "stack":
            add(name, stack(sources), sources, "two renders of the same camera stacked; no text", note)
        elif kind == "grid":
            add(name, grid(sources), sources, "8 renders, resized, placed in a 4x2 grid; no text", note)
        else:
            add(name, lod(sources), sources, "4 renders in a 2x2 grid; labels 'LOD0 / LOD1 + triangle count' (from "
                ".work/ImportReport_FarmProcessing.txt, equal to the rendered meshes); triangle edges drawn in Unity by the capture tool", note)

    video = os.path.join(OUT, "V1_Mechanisms.mp4")
    if os.path.exists(video):
        manifest.insert(0, entry("V1_Mechanisms.mp4", [], "frames rendered in the Unity Editor (FarmProcessingVideo.txt), title "
                                 "'FARM PROCESSING' on the first 2 s, encoded with ffmpeg libx264 crf 18; no audio",
                                 "Video: the mechanisms at work", shots))
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    json.dump({"pack": "Farm Processing", "renderer": "Unity 6000.3.10f1, URP 17.3, Editor camera renders (no post-processing)",
               "built": datetime.date.today().isoformat(), "head_commit": commit,
               "title_font": "Montserrat (SIL OFL 1.1), Media/tools/fonts", "files": manifest},
              open(os.path.join(MEDIA, "media-manifest_v2.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    contact([m["file"] for m in manifest if m["file"].endswith(".png")])
    print(len(manifest), "entries")


def contact(files):
    cols, cw, ch = 4, 480, 340
    sheet = Image.new("RGB", (cols * cw, ((len(files) + cols - 1) // cols) * ch), (244, 236, 222))
    d = ImageDraw.Draw(sheet)
    f = font(17, "SemiBold")
    for i, name in enumerate(files):
        im = Image.open(os.path.join(MEDIA, name)).convert("RGB")
        size = im.size
        if size[0] > cw - 16 or size[1] > ch - 44:
            im.thumbnail((cw - 16, ch - 44), Image.LANCZOS)
        x, y = (i % cols) * cw, (i // cols) * ch
        sheet.paste(im, (x + 8, y + 8))
        d.text((x + 8, y + ch - 30), "%s  %dx%d" % (os.path.basename(name)[:-4], *size), font=f, fill=(31, 50, 53))
    sheet.save(os.path.join(MEDIA, "FINAL_CONTACT_SHEET_v2.jpg"), quality=90)


def video(frames):
    os.makedirs(OUT, exist_ok=True)
    names = sorted(n for n in os.listdir(frames) if re.fullmatch(r"frame_\d{5}\.jpg", n))
    assert names and names[-1] == "frame_%05d.jpg" % (len(names) - 1), "frame sequence has gaps"
    work = tempfile.mkdtemp(prefix="fp_video_")
    try:
        for i, n in enumerate(names):
            src, dst = os.path.join(frames, n), os.path.join(work, n)
            if i < 60:
                alpha = 1.0 if i < 45 else (60 - i) / 15.0
                plate(Image.open(src).convert("RGB"), 0.17, alpha=alpha).save(dst, quality=95)
            else:
                shutil.copyfile(src, dst)
        target = os.path.join(OUT, "V1_Mechanisms.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(work, "frame_%05d.jpg"),
                        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-color_range", "tv",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-movflags", "+faststart", target], check=True)
        print(len(names), "frames ->", target)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "video":
        video(sys.argv[2])
    else:
        images()
