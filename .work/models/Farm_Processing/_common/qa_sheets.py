# qa_sheets.py - composes the QA sheets from qa_render.py output.   python -I qa_sheets.py <tmp renders dir> <repo>
import sys, os
from PIL import Image, ImageDraw, ImageFont

TMP, REPO = sys.argv[1], sys.argv[2]
QA = os.path.join(REPO, 'AssetStore', 'FarmProcessing', 'QA', 'Models')
BG = (0xc7, 0xcc, 0xd3); WHITE = (255, 255, 255)
IDS = ['02', '05', '10']
TITLE = {'02': 'STA-02 cheese press', '05': 'STA-05 juice press', '10': 'STA-10 oil press'}
try: FONT = ImageFont.truetype('arial.ttf', 22); SMALL = ImageFont.truetype('arial.ttf', 17)
except OSError: FONT = SMALL = ImageFont.load_default()

def load(state, n, view): return Image.open(os.path.join(TMP, state, f'{n}_{view}.png')).convert('RGBA')
def colour(im, bg=BG):
    c = Image.new('RGB', im.size, bg); c.paste(im, (0, 0), im); return c
def silhouette(im):
    mask = im.getchannel('A').point(lambda a: 255 if a > 110 else 0)
    c = Image.new('RGB', im.size, WHITE); c.paste((18, 18, 18), (0, 0), mask); return c
def thumb(im, sil=False, size=128):
    """crop to content, fit into a size x size cell (what a store thumbnail shows)"""
    box = im.getchannel('A').getbbox(); crop = im.crop(box)
    s = max(crop.size) * 1.08; sq = Image.new('RGBA', (int(s), int(s)), (0, 0, 0, 0))
    sq.paste(crop, ((sq.width - crop.width) // 2, (sq.height - crop.height) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)
    return silhouette(sq) if sil else colour(sq)

def sheet(path, title, rows, cell=420):
    """rows: [(label, height, fn(id) -> image)]"""
    lw = 190; W = lw + cell * 3; H = 80 + sum(h for _, h, _ in rows)
    S = Image.new('RGB', (W, H), (244, 244, 246)); d = ImageDraw.Draw(S)
    d.text((14, 12), title, fill=(20, 20, 20), font=FONT)
    for i, n in enumerate(IDS): d.text((lw + i * cell + 12, 48), TITLE[n], fill=(20, 20, 20), font=FONT)
    y = 80
    for label, h, fn in rows:
        d.multiline_text((12, y + h // 2 - 20), label, fill=(40, 40, 40), font=SMALL)
        for i, n in enumerate(IDS):
            im = fn(n)
            if im.width > cell - 6 or im.height > h - 6: im.thumbnail((cell - 6, h - 6), Image.LANCZOS)
            S.paste(im, (lw + i * cell + (cell - im.width) // 2, y + (h - im.height) // 2))
        d.line([(0, y), (W, y)], fill=(180, 180, 184))
        y += h
    S.save(path); print('sheet', path, S.size)

def pair128(state, n):
    a, b = thumb(load(state, n, '34')), thumb(load(state, n, '34'), sil=True)
    c = Image.new('RGB', (272, 128), (244, 244, 246)); c.paste(a, (0, 0)); c.paste(b, (144, 0)); return c

for state in ('before', 'after'):
    out = os.path.join(QA, state); os.makedirs(out, exist_ok=True)
    for n in IDS:
        for v in ('34', 'front', 'side'):
            colour(load(state, n, v)).save(os.path.join(out, f'FMS_Workshop_STA_{n}_{v}.png'))

sheet(os.path.join(QA, 'STA_trio_after.png'), 'AFTER - three different machines (same scale in every cell: 2.15 m)', [
    ('3/4 colour', 420, lambda n: colour(load('after', n, '34'))),
    ('3/4\nblack silhouette', 420, lambda n: silhouette(load('after', n, '34'))),
    ('front\nblack silhouette', 420, lambda n: silhouette(load('after', n, 'front'))),
    ('side (-X)\nblack silhouette', 420, lambda n: silhouette(load('after', n, 'side'))),
    ('128 px\nthumbnail (1:1)', 150, lambda n: pair128('after', n))])
sheet(os.path.join(QA, 'STA_before_after.png'), 'BEFORE vs AFTER (same scale in every cell: 2.15 m)', [
    ('BEFORE\n3/4 colour', 400, lambda n: colour(load('before', n, '34'))),
    ('AFTER\n3/4 colour', 400, lambda n: colour(load('after', n, '34'))),
    ('BEFORE\n3/4 silhouette', 400, lambda n: silhouette(load('before', n, '34'))),
    ('AFTER\n3/4 silhouette', 400, lambda n: silhouette(load('after', n, '34'))),
    ('BEFORE\nfront silhouette', 400, lambda n: silhouette(load('before', n, 'front'))),
    ('AFTER\nfront silhouette', 400, lambda n: silhouette(load('after', n, 'front'))),
    ('BEFORE\n128 px', 150, lambda n: pair128('before', n)),
    ('AFTER\n128 px', 150, lambda n: pair128('after', n))])
sheet(os.path.join(QA, 'STA_views_after.png'), 'AFTER - orthographic front and side views', [
    ('front (-Y)', 420, lambda n: colour(load('after', n, 'front'))),
    ('side (-X)', 420, lambda n: colour(load('after', n, 'side')))])
# LOD1 sheet: whole stations, thumbnails and large crops of the places where colour borders matter
CROP_DIR = os.path.join(TMP, 'lodcrops')
CROPS = [('02_mould', 'STA-02 perforated mould'), ('02_pail', 'STA-02 pail hoops'), ('02_lever', 'STA-02 lever and weight'),
         ('05_jug', 'STA-05 jug band'), ('05_basket', 'STA-05 basket and mash'), ('05_handle', 'STA-05 screw and handle'),
         ('10_chamber', 'STA-10 chamber and screw'), ('10_bottle', 'STA-10 bottle label'), ('10_hopper', 'STA-10 hopper and wheel'),
         ('10_cakes', 'STA-10 cakes')]
has_old = os.path.isfile(os.path.join(CROP_DIR, '02_mould_old.png'))
cols = [('lod0', 'LOD0'), ('lod1', 'LOD1 now (authored)')] + ([('old', 'LOD1 before (shared decimate)')] if has_old else [])
cell, lw, top = 450, 230, 80 + 400 + 150
W = max(lw + cell * 3, 1450); H = top + 40 + cell * len(CROPS) // 1
S = Image.new('RGB', (W, 80 + 400 * 2 + 150 + 60 + cell * len(CROPS)), (244, 244, 246)); d = ImageDraw.Draw(S)
d.text((14, 12), 'LOD1 check - authored LOD1 parts (STA-02 / STA-05 / STA-10)', fill=(20, 20, 20), font=FONT)
for i, n in enumerate(IDS): d.text((lw + i * 400 + 12, 48), TITLE[n], fill=(20, 20, 20), font=FONT)
y = 80
for label, view, h in (('LOD0', '34', 400), ('LOD1', '34_lod1', 400), ('LOD1\n128 px', None, 150)):
    d.multiline_text((12, y + h // 2 - 20), label, fill=(40, 40, 40), font=SMALL)
    for i, n in enumerate(IDS):
        im = colour(load('after', n, view)) if view else thumb(load('after', n, '34_lod1'))
        if im.width > 394: im.thumbnail((394, 394), Image.LANCZOS)
        S.paste(im, (lw + i * 400 + (400 - im.width) // 2, y + (h - im.height) // 2))
    y += h
y += 20
for j, (_, title) in enumerate(cols): d.text((lw + j * cell + 12, y), title, fill=(20, 20, 20), font=FONT)
y += 40
for cid, title in CROPS:
    d.text((12, y + cell // 2 - 10), title.replace(' ', '\n', 1) if len(title) > 22 else title, fill=(40, 40, 40), font=SMALL)
    for j, (tag, _) in enumerate(cols):
        S.paste(colour(Image.open(os.path.join(CROP_DIR, f'{cid}_{tag}.png')).convert('RGBA')).resize((cell - 6, cell - 6), Image.LANCZOS),
                (lw + j * cell + 3, y + 3))
    d.line([(0, y), (W, y)], fill=(180, 180, 184))
    y += cell
S = S.crop((0, 0, W, y))
S.save(os.path.join(QA, 'STA_lod1_check.png')); print('sheet', os.path.join(QA, 'STA_lod1_check.png'), S.size)
