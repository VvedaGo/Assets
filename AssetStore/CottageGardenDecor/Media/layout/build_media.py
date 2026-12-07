"""Build the store PNGs from the accepted Unity renders in raw_v2."""

import re
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

LAYOUT = Path(__file__).resolve().parent
MEDIA = LAYOUT.parent
RAW = MEDIA / "raw_v2"
FINAL = MEDIA / "final"
WORK = MEDIA.parents[2] / ".work"
IMPORT_REPORT = WORK / "ImportReport_CottageGardenDecor.txt"
CHECKS = WORK / "pipeline" / "CottageGardenDecor" / "media_checks_v2"
FONT = LAYOUT / "fonts" / "Montserrat.ttf"

GALLERY_SIZE = (2400, 1600)
TITLE = "COTTAGE GARDEN DECOR"
TAGLINE = "LOW POLY COTTAGE GARDEN"
DARK = "#20242A"
ACCENT = "#C8473B"
CREAM = "#FFF4DE"
WHITE = "#FFFFFF"
RESAMPLE = Image.Resampling.LANCZOS

CLOSEUPS = (
    "08_Closeup_Swing",
    "08_Closeup_TopiaryUrn",
    "08_Closeup_InsectHotelBirdbath",
    "08_Closeup_IronArchPond",
)

COMPOSITIONS = (
    "12_Compositions_1_RoseArchEntrance",
    "12_Compositions_2_PergolaTerrace",
    "12_Compositions_3_GazeboRetreat",
    "12_Compositions_4_FountainParterre",
    "12_Compositions_5_WalledPondCorner",
    "12_Compositions_6_WildlifeLawn",
)


def validate_png(image, size):
    if image.format != "PNG" or image.mode != "RGB" or image.size != size:
        raise ValueError(f"Expected RGB PNG {size}, got {image.format} {image.mode} {image.size}: {image.filename}")


def render(name, size):
    with Image.open(RAW / f"{name}.png") as image:
        validate_png(image, size)
        return image.copy()


def font(size, weight):
    face = ImageFont.truetype(FONT, size)
    face.set_variation_by_axes([weight])
    return face


def plate_line(draw, value, left, top, bottom, face, color):
    ink_left, ink_top, _, ink_bottom = draw.textbbox((0, 0), value, font=face)
    y = (top + bottom - ink_top - ink_bottom) // 2
    spacing = face.size * 0.035
    for index, glyph in enumerate(value):
        x = left - ink_left + face.getlength(value[:index]) + index * spacing
        draw.text((round(x), y), glyph, font=face, fill=color)


def title_page(source, size, plate_top, accent_top, title_size, tagline_size):
    page = render(source, size)
    width, height = size
    draw = ImageDraw.Draw(page)
    draw.rectangle((0, plate_top, width - 1, accent_top - 1), fill=DARK)
    draw.rectangle((0, accent_top, width - 1, height - 1), fill=ACCENT)
    # Keep the left inset empty for the series logo.
    left = width // 10
    plate_line(draw, TITLE, left, plate_top, accent_top, font(title_size, 900), CREAM)
    plate_line(draw, TAGLINE, left, accent_top, height, font(tagline_size, 750), WHITE)
    return page


def closeups():
    tile_size = (1194, 796)
    # Preserve the 3:2 ratio with 12 px and 8 px internal gutters.
    tiles = [render(name, (1200, 800)) for name in CLOSEUPS]
    sky = tiles[0].getpixel((0, 400))
    page = Image.new("RGB", GALLERY_SIZE, sky)
    for index, tile in enumerate(tiles):
        at = (index % 2 * 1206, index // 2 * 804)
        page.paste(tile.resize(tile_size, RESAMPLE), at)
    return page


def compositions():
    page = Image.new("RGB", GALLERY_SIZE)
    for index, name in enumerate(COMPOSITIONS):
        page.paste(render(name, (800, 800)), (index % 3 * 800, index // 3 * 800))
    return page


def gazebo_triangle_counts():
    rows = IMPORT_REPORT.read_text(encoding="utf-8-sig").splitlines()
    matches = [
        match for row in rows
        if (match := re.match(r"^STR/FMS_Garden_Gazebo\s+tris\s+(\d+)\s+parts\s+\d+\s+LOD1\s+(\d+)\b", row))
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one gazebo triangle-count row in {IMPORT_REPORT}")
    lod0, lod1 = map(int, matches[0].groups())
    return lod0, lod1


def technical():
    page = render("09_Technical", GALLERY_SIZE)
    draw = ImageDraw.Draw(page)
    face = font(46, 700)
    for index, count in enumerate(gazebo_triangle_counts()):
        label = f"LOD{index} · {count:,} tris"
        draw.text((600 + index * 1200, 1350), label, font=face, fill=DARK, anchor="mm")
    return page


def builds():
    icon = render("IconSource", (1024, 1024)).crop((25, 25, 999, 999))
    yield "01_Icon", (160, 160), icon.resize((160, 160), RESAMPLE)
    yield "01_Icon_1024", (1024, 1024), icon.resize((1024, 1024), RESAMPLE)

    card = title_page("Card", (1260, 840), 550, 737, 72, 43)
    yield "02_Card", (420, 280), card.resize((420, 280), RESAMPLE)
    yield "02_Card_1260x840", (1260, 840), card
    yield "03_Cover", (1950, 1300), title_page("Cover", (1950, 1300), 1014, 1197, 114, 52)
    yield "04_Social", (1200, 630), RAW / "Social.png"

    # Number the exports in the Gallery order section of raw_v2/MANIFEST.md.
    yield "05_Hero", GALLERY_SIZE, RAW / "05_Hero.png"
    yield "06_DetailsA", GALLERY_SIZE, RAW / "06_DetailsA.png"
    yield "07_Closeups", GALLERY_SIZE, closeups()
    yield "08_DetailsB", GALLERY_SIZE, RAW / "07_DetailsB.png"
    yield "09_Compositions", GALLERY_SIZE, compositions()
    yield "10_Demo", GALLERY_SIZE, RAW / "10_Demo.png"
    yield "11_Modules", GALLERY_SIZE, RAW / "13_Modules.png"
    yield "12_VariantsA", GALLERY_SIZE, RAW / "11a_Variants.png"
    yield "13_VariantsB", GALLERY_SIZE, RAW / "11b_Variants.png"
    yield "14_CatalogA", GALLERY_SIZE, RAW / "14a_Catalog.png"
    yield "15_CatalogB", GALLERY_SIZE, RAW / "14b_Catalog.png"
    yield "16_Technical", GALLERY_SIZE, technical()


def main():
    FINAL.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".media-v2-", dir=FINAL) as staging:
        for name, size, item in builds():
            path = Path(staging) / f"{name}.png"
            if isinstance(item, Path):
                copyfile(item, path)
            else:
                item.save(path, optimize=True)
            with Image.open(path) as image:
                validate_png(image, size)
                image.verify()
            print(f"{path.name}: {size[0]}x{size[1]}")
        for path in Path(staging).glob("*.png"):
            path.replace(FINAL / path.name)

    CHECKS.mkdir(parents=True, exist_ok=True)
    with Image.open(FINAL / "01_Icon.png") as icon:
        icon.resize((60, 60), RESAMPLE).save(CHECKS / "01_Icon_60_check.png")


if __name__ == "__main__":
    main()
