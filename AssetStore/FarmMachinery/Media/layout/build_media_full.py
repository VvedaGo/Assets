# Final Full store images from the Unity renders in Full/Media/rework (STORE-12..14). Run: python build_media_full.py
# Only resizing, grid layout, the product name over a darkened lower band on Card and Cover, the column labels LOD0 / LOD1
# on 09 and, on the icon, +6 % brightness and the series corner badge 3D (STORE-26: owner decision 2026-12-03).
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).resolve().parent
FULL = HERE.parent.parent / 'Full'
RAW, DET, OUT = FULL / 'Media/rework/stills', FULL / 'Media/rework/details', FULL / 'Media/final'
ATLAS = HERE.parents[3] / 'Assets/FarmMachinery/Lite/Art/Textures'
BG = (233, 233, 236)


def load(path, size=None):
    im = Image.open(path).convert('RGB')
    if size and im.size != size:
        assert abs(im.width / im.height - size[0] / size[1]) < 0.01, (path.name, im.size, size)
        im = im.resize(size, Image.LANCZOS)
    return im


def fit(path, w, h):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def font(size, weight):
    f = ImageFont.truetype(str(HERE / 'fonts/Montserrat.ttf'), size)
    f.set_variation_by_name(weight)
    return f


def titled(im):
    w, h = im.size
    band = int(h * 0.30)
    shade = Image.new('L', (1, band))
    for y in range(band):
        shade.putpixel((0, y), int(215 * min(1.0, y / (band * 0.75))))
    im = im.copy()
    im.paste(Image.new('RGB', (w, band), (26, 29, 33)), (0, h - band), shade.resize((w, band)))
    d = ImageDraw.Draw(im)
    title, tag = font(int(h * 0.098), 'ExtraBold'), font(int(h * 0.040), 'SemiBold')
    d.text((w / 2, h * 0.862), 'FARM MACHINERY', font=title, fill=(242, 230, 201), anchor='mm')
    d.text((w / 2, h * 0.945), 'ANIMATED LOW POLY', font=tag, fill=(255, 255, 255), anchor='mm')
    return im


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / name, optimize=True)
    print(name, im.size)


def badged(im):
    """the icon with the corner badge of the series: the machine moves down and right to leave room for the red triangle"""
    corner = im.getpixel((4, 4))
    box = ImageChops.difference(im, Image.new('RGB', im.size, corner)).convert('L').point(lambda v: 255 if v > 10 else 0).getbbox()
    side = int(max(box[2] - box[0], box[3] - box[1]) * 1.18)
    canvas = Image.new('RGB', (side, side), corner)
    canvas.paste(im, (int(side * 0.545) - (box[0] + box[2]) // 2, int(side * 0.560) - (box[1] + box[3]) // 2))
    canvas = canvas.resize((1024, 1024), Image.LANCZOS)
    d = ImageDraw.Draw(canvas)
    d.polygon(((0, 0), (310, 0), (0, 310)), fill=(200, 71, 59))
    d.text((104, 88), '3D', font=font(112, 'Black'), anchor='mm', fill=(255, 255, 255))
    return canvas


def lod_labels(im):
    d = ImageDraw.Draw(im)
    for x, label in ((470, 'LOD0'), (1240, 'LOD1')):
        d.text((x, 1530), label, font=font(56, 'SemiBold'), anchor='mm', fill=(24, 28, 34))
    return im


def grid(size, cells):
    canvas = Image.new('RGB', size, BG)
    for path, box in cells:
        canvas.paste(fit(path, box[2], box[3]), (box[0], box[1]))
    return canvas


def main():
    for old in OUT.glob('*'):
        old.unlink()
    icon = ImageEnhance.Brightness(load(RAW / 'Icon_Full_Icon.png', (1024, 1024))).enhance(1.06)
    icon = badged(icon)
    save(icon, '01_Icon_1024.png'); save(icon.resize((160, 160), Image.LANCZOS), '01_Icon.png')
    card = titled(load(RAW / 'Card_Full_Card.png', (1260, 840)))
    save(card, '02_Card_1260x840.png'); save(card.resize((420, 280), Image.LANCZOS), '02_Card.png')
    save(titled(load(RAW / 'Cover_Full_Cover.png', (1950, 1300))), '03_Cover.png')
    save(load(RAW / 'Hero_Full_Social.png', (1200, 630)), '04_Social.png')
    save(load(RAW / 'Hero_Full_Hero.png', (2400, 1600)), '05_Hero.png')
    save(load(RAW / 'Catalog_06_Full_Sheet.png', (2400, 1600)), '06_FullCollection.png')
    g = 8
    save(grid((2400, 1600), [(DET / f'{n}.png', ((i % 2) * (1200 + g // 2), (i // 2) * (800 + g // 2), 1200 - g // 2, 800 - g // 2))
                             for i, n in enumerate(('cab', 'header', 'baler', 'forage'))]), '07_Closeups.png')
    save(load(RAW / 'Catalog_08_ColourVariants_Sheet.png', (2400, 1600)), '08_VariantsAndModules.png')
    save(lod_labels(load(RAW / 'Catalog_09_Technical_Sheet.png', (2400, 1600))), '09_Technical.png')
    save(load(DET / 'beauty.png', (2400, 1600)), '10_Demo.png')
    save(load(RAW / 'Catalog_11_Harvest_Sheet.png', (2400, 1600)), '11_CategoryDetails.png')
    cmp = lambda n: RAW / f'Catalog_12_Compositions_CMP_0{n}.png'
    save(grid((2400, 1600), [(cmp(4), (0, 133, 1196, 798)), (cmp(5), (1204, 133, 1196, 798))] +
                            [(cmp(n), (i * 802, 939, 796, 528)) for i, n in enumerate((1, 2, 3))]), '12_Compositions.png')
    mats = grid((2400, 1600), [(RAW / 'Catalog_13_Materials_Models.png', (0, 0, 1596, 1346)), (RAW / 'Catalog_13_Materials_Close.png', (1604, 0, 796, 1346))])
    for i, colour in enumerate(('Red', 'Green', 'Blue')):
        mats.paste(Image.open(ATLAS / f'T_FarmMachinery_{colour}_BaseColor.png').convert('RGB').resize((224, 224), Image.NEAREST), (804 + i * 284, 1362))
    save(mats, '13_Materials.png')
    save(load(RAW / 'Catalog_08_Poses_Sheet.png', (2400, 1600)), '14_PosesAndLoads.png')


main()
