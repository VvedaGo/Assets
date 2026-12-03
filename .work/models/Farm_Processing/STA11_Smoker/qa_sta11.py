# QA renders and sheets for STA-11: before / after, door closed / open, racks out, LOD0 vs LOD1.
# 1) blender --background --factory-startup --python qa_sta11.py -- render <after art dir> <before art dir> <tmp>
# 2) python -I qa_sta11.py sheets <tmp> <repo>
# <before art dir> holds the previous FBX (with .fbm); the old model stores the door open by 100 deg as well.
import sys, os, math
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
VIEWS = [  # id, title, view, door angle from closed, rack slide, ortho width, target
    ('stored', 'stored pose (preview side, +X)', (0.48, -1.0, 0.40), 100, 0.0, 2.25, (-0.02, -0.28, 0.88)),
    ('closed', 'door closed, front-left', (-0.45, -1.0, 0.30), 0, 0.0, 2.25, (-0.02, -0.05, 0.88)),
    ('closed_side', 'door closed, left side', (-1.0, -0.02, 0.0), 0, 0.0, 2.25, (0.0, -0.03, 0.88)),
    ('open_left', 'door open 100, front-left', (-0.62, -1.0, 0.36), 100, 0.0, 2.25, (-0.02, -0.28, 0.88)),
    ('racks', 'door 100, racks out 220 mm', (0.48, -1.0, 0.55), 100, 0.22, 2.25, (-0.02, -0.28, 0.88)),
    ('hinge', 'hinge close-up, closed', (-0.75, -1.0, 0.30), 0, 0.0, 0.52, (-0.28, -0.36, 0.72)),
    ('edge', 'rack edge at the front post, from above', (0.0, -0.55, 1.0), 100, 0.11, 0.52, (0.24, -0.30, 1.00)),
    ('top', 'top view, door half open (45)', (0.0, -0.01, 1.0), 45, 0.0, 1.75, (0.0, -0.30, 0.9))]
HINGE = {'before': (-0.315, -0.337, 0.5), 'after': (-0.33, -0.408, 0.5)}

if args[0] == 'render':
    import bpy
    from mathutils import Vector, Matrix
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_common'))
    import station_render
    after, before, tmp = Path(args[1]), Path(args[2]), Path(args[3]); tmp.mkdir(parents=True, exist_ok=True)
    def shot(root, lod, view, theta, slide, ortho, target, state, out):
        station_render.load_fbx(str(root / 'Meshes' / 'FMS_Workshop_STA_11.fbx'), lod=False)
        suffix = ('_LOD1', '_Low1')
        objs = []
        for o in bpy.context.scene.objects:
            if o.type != 'MESH': continue
            o.hide_render = o.name.endswith(suffix) != lod
            if not o.hide_render:
                objs.append(o)
                for m in o.data.materials:
                    for nd in m.node_tree.nodes:
                        if nd.type == 'TEX_IMAGE': nd.interpolation = 'Closest'
        bpy.context.view_layer.update()
        h = Vector(HINGE[state])
        for o in objs:
            M = None
            if '_Door' in o.name: M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(100 - theta), 4, 'Z') @ Matrix.Translation(-h)
            elif '_Rack' in o.name: M = Matrix.Translation((0, -slide, 0))
            if M: o.matrix_world = M @ o.matrix_world
        bpy.context.view_layer.update()
        station_render.preview(objs, str(out), view=view, size=(560, 560), transparent=True, ortho=ortho, target=target, sun_e=3.4)
    for vid, _, view, theta, slide, ortho, target in VIEWS:
        shot(before, False, view, theta, slide, ortho, target, 'before', tmp / f'{vid}_before.png')
        shot(after, False, view, theta, slide, ortho, target, 'after', tmp / f'{vid}_after.png')
    for vid in ('stored', 'closed'):
        v = next(x for x in VIEWS if x[0] == vid)
        shot(after, True, v[2], v[3], v[4], v[5], v[6], 'after', tmp / f'{vid}_lod1.png')
        shot(before, True, v[2], v[3], v[4], v[5], v[6], 'before', tmp / f'{vid}_lod1old.png')
    for tag, root, lod, state in (('lod0', after, False, 'after'), ('lod1', after, True, 'after'), ('old', before, True, 'before')):
        shot(root, lod, (0.48, -1.0, 0.40), 100, 0.0, 0.85, (0.12, -0.2, 0.22), state, tmp / f'crop_base_{tag}.png')
        shot(root, lod, (0.48, -1.0, 0.40), 100, 0.0, 0.95, (0.05, -0.1, 1.45), state, tmp / f'crop_roof_{tag}.png')
        shot(root, lod, (0.48, -1.0, 0.40), 100, 0.0, 0.85, (-0.25, -0.55, 0.85), state, tmp / f'crop_door_{tag}.png')
else:
    from PIL import Image, ImageDraw, ImageFont
    tmp, repo = Path(args[1]), Path(args[2]); qa = repo / 'AssetStore' / 'FarmProcessing' / 'QA' / 'Models' / 'STA11'
    qa.mkdir(parents=True, exist_ok=True)
    try: F = ImageFont.truetype('arial.ttf', 20)
    except OSError: F = ImageFont.load_default()
    BG = (0xc7, 0xcc, 0xd3)
    def img(name, size=480):
        im = Image.open(tmp / name).convert('RGBA'); c = Image.new('RGB', im.size, BG); c.paste(im, (0, 0), im)
        return c.resize((size, size), Image.LANCZOS)
    def sheet(out, title, cols, rows, cell=480, lw=210):
        S = Image.new('RGB', (lw + cell * len(cols), 80 + cell * len(rows)), (244, 244, 246)); d = ImageDraw.Draw(S)
        d.text((14, 12), title, fill=(20, 20, 20), font=F)
        for i, c in enumerate(cols): d.text((lw + i * cell + 12, 46), c, fill=(20, 20, 20), font=F)
        for j, (label, names) in enumerate(rows):
            d.multiline_text((12, 80 + j * cell + cell // 2 - 24), label.replace(', ', ',\n'), fill=(40, 40, 40), font=F)
            for i, n in enumerate(names): S.paste(img(n, cell - 6), (lw + i * cell + 3, 80 + j * cell + 3))
        S.save(qa / out); print('sheet', qa / out, S.size)
    sheet('STA11_before_after.png', 'STA-11 smoker: BEFORE vs AFTER', ['BEFORE', 'AFTER'],
          [(t, [f'{v}_before.png', f'{v}_after.png']) for v, t, *_ in VIEWS], cell=520)
    sheet('STA11_lod1_check.png', 'STA-11 LOD1: LOD0 | authored LOD1 | previous LOD1 (decimate)', ['LOD0', 'LOD1 now', 'LOD1 before'],
          [('stored pose', ['stored_after.png', 'stored_lod1.png', 'stored_lod1old.png']),
           ('door closed', ['closed_after.png', 'closed_lod1.png', 'closed_lod1old.png']),
           ('brick base', [f'crop_base_{t}.png' for t in ('lod0', 'lod1', 'old')]),
           ('roof and flue', [f'crop_roof_{t}.png' for t in ('lod0', 'lod1', 'old')]),
           ('door', [f'crop_door_{t}.png' for t in ('lod0', 'lod1', 'old')])])
    for v in ('stored', 'closed', 'closed_side', 'open_left', 'racks'):
        img(f'{v}_after.png', 560).save(qa / f'after_{v}.png')
        img(f'{v}_before.png', 560).save(qa / f'before_{v}.png')
    Image.open(repo / 'art' / 'Farm_Processing' / 'Previews' / 'FMS_Workshop_STA_11_Preview.png').save(qa / 'after_FMS_Workshop_STA_11_Preview.png')
