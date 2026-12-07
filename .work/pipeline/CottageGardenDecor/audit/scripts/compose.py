"""Compose audit sheets from Blender panel cache. Usage: python compose.py <cache> <audit_dir> <meshes_dir> <cs_file>"""
import sys, os, re, json, csv
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
cache, audit, meshes, cs = sys.argv[1:5]
rel = lambda p: os.path.relpath(p, os.path.dirname(audit.rstrip('/\\').rstrip('/'))).replace('\\', '/')
def font(sz):
    for f in ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf'):
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()
F18, F24, F30 = font(18), font(24), font(30)
src = open(cs, encoding='utf-8').read()
idmap = dict(re.findall(r'\{\s*"([A-Z]{3}-\d\d(?:_\w+)?)"\s*,\s*"(\w+)"\s*\}', src))
name2id = {'FMS_Garden_' + v: k for k, v in idmap.items()}
files = sorted(f[:-4] for f in os.listdir(meshes) if f.endswith('.fbx'))
meta = {n: json.load(open(os.path.join(cache, n, 'meta.json'))) for n in files if os.path.exists(os.path.join(cache, n, 'meta.json'))}
def P(n, v): return Image.open(os.path.join(cache, n, v + '.png')).convert('RGB')
def label(im, text, xy=(8, 6), f=F18, fill=(20, 20, 20)):
    d = ImageDraw.Draw(im); w = d.textlength(text, font=f)
    d.rectangle([xy[0] - 3, xy[1] - 2, xy[0] + w + 3, xy[1] + f.size + 4], fill=(255, 255, 255)); d.text(xy, text, font=f, fill=fill)
os.makedirs(audit + '/views', exist_ok=True); os.makedirs(audit + '/groups', exist_ok=True); os.makedirs(audit + '/lod', exist_ok=True)
out = {'views': [], 'groups': [], 'lod': []}
# 1 views
VN = [('front', 'FRONT (-Y)'), ('back', 'BACK (+Y)'), ('left', 'LEFT (-X)'), ('top', 'TOP'), ('3q', '3/4 front-right 25deg')]
for n in files:
    if n not in meta: continue
    i = name2id.get(n, '?'); base = n[len('FMS_Garden_'):]
    sheet = Image.new('RGB', (512 * 5, 512), (233, 233, 236))
    for k, (v, t) in enumerate(VN):
        im = P(n, v); label(im, t); sheet.paste(im, (512 * k, 0))
    label(sheet, f'{i}  {n}.fbx', (8, 512 - 34), F24)
    fn = f'{audit}/views/{i}.png'.replace('?', 'X'); sheet.save(fn); out['views'].append(fn)
# 2 groups
G = {'arches': ['STR-01', 'STR-02', 'STR-03', 'STR-07'], 'pavilions': ['STR-04', 'STR-05', 'STR-06'],
     'modules': [f'MOD-{k:02d}' for k in range(1, 10)],
     'beds': ['FLB-01', 'FLB-01_Planted', 'FLB-02', 'FLB-02_Planted', 'FLB-03', 'FLB-03_Planted'],
     'water': ['WTR-01', 'WTR-02', 'WTR-03'], 'ornaments': [f'ORN-{k:02d}' for k in range(1, 6)],
     'furniture': [f'FUR-{k:02d}' for k in range(1, 6)], 'plants': [f'PLT-{k:02d}' for k in range(1, 7)],
     'topiary': [f'TOP-{k:02d}' for k in range(1, 5)]}
for g, ids in G.items():
    items = []
    for i in ids:
        n = 'FMS_Garden_' + idmap.get(i, '')
        if n in meta: items.append((i, n))
        else: print('group item without FBX/render:', g, i, n)
    W = 512 * len(items)
    sheet = Image.new('RGB', (W, 512 * 3 + 40), (255, 255, 255))
    for k, (i, n) in enumerate(items):
        c = P(n, '3q'); s = P(n, '3q_sil')
        low = c.resize((128, 128), Image.BOX).resize((512, 512), Image.NEAREST)
        for r, im in enumerate((c, s, low)):
            sheet.paste(im, (512 * k, 40 + 512 * r))
        label(sheet, f'{i} {n[11:]}', (512 * k + 8, 44), F18)
    d = ImageDraw.Draw(sheet); d.text((8, 6), f'GROUP {g}: row1 colour 3/4 | row2 silhouette | row3 128px nearest', font=F24, fill=(0, 0, 0))
    fn = f'{audit}/groups/{g}.png'; sheet.save(fn); out['groups'].append(fn)
# 3 lod
for n in files:
    if n not in meta or not meta[n]['lod1']: continue
    nodes = meta[n]['nodes']
    t0 = sum(x['tris'] for x in nodes if not x['is_lod1']); t1 = sum(x['tris'] for x in nodes if x['is_lod1'])
    sheet = Image.new('RGB', (2048, 2048 + 60 * 2 + 40), (255, 255, 255))
    d = ImageDraw.Draw(sheet); d.text((8, 6), f'{n}  LOD0 vs LOD1 (shared framing)', font=F30, fill=(0, 0, 0))
    for r, v in enumerate(('3q', 'front')):
        y = 40 + r * (1024 + 60)
        for c, tag in enumerate(('lod0', 'lod1')):
            sheet.paste(P(n, f'{tag}_{v}'), (1024 * c, y))
            d.text((1024 * c + 10, y + 1024 + 8), f'{tag.upper()} ({"3/4" if v=="3q" else "front"}): {t0 if c==0 else t1} tris', font=F30, fill=(0, 0, 0))
    fn = f'{audit}/lod/{n[11:]}.png'; sheet.save(fn); out['lod'].append(fn)
# 4 counts + index
with open(audit + '/counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['file', 'node', 'is_lod1', 'tris', 'bbox_x', 'bbox_y', 'bbox_z'])
    for n in files:
        if n not in meta: continue
        nodes = meta[n]['nodes']
        for x in nodes: w.writerow([n + '.fbx', x['node'], int(x['is_lod1']), x['tris']] + x['bbox'])
        for lod in (0, 1):
            sel = [x for x in nodes if x['is_lod1'] == bool(lod)]
            if not sel: continue
            mn = [min(x['min'][a] for x in sel) for a in range(3)]; mx = [max(x['max'][a] for x in sel) for a in range(3)]
            w.writerow([n + '.fbx', f'*TOTAL_LOD{lod}*', lod, sum(x['tris'] for x in sel)] + [round(mx[a] - mn[a], 4) for a in range(3)])
with open(audit + '/index.md', 'w', encoding='utf-8') as fh:
    fh.write('# CottageGardenDecor audit sheets\n\nGenerated headless (Blender 5.2, EEVEE). Bbox axes are Blender world after FBX import (X width, Y depth, Z height), metres.\n\n')
    for k, t in (('views', 'STORE-04 four-view sheets (front -Y | back | left -X | top | 3/4)'), ('groups', 'STORE-01 group sheets'), ('lod', 'STORE-05 LOD sheets')):
        fh.write(f'## {t} ({len(out[k])})\n\n')
        for p in out[k]: fh.write(f'- {rel(p)}\n')
        fh.write('\n')
    fh.write('## Data\n\n- counts.csv\n')
print({k: len(v) for k, v in out.items()})
