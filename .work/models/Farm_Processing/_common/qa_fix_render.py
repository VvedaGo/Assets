# qa_fix_render.py - before / after renders for the independent-QA fixes (D1 door brace, D2 LOD1, D4 hanging items).
# "before" = FBX files in <before root> (a copy of Assets/FarmProcessing/Art/Models taken before the hand-over),
# "after"  = art/Farm_Processing/Meshes.
# 1) blender --background --factory-startup --python qa_fix_render.py -- render <before models root> <tmp>
# 2) python -I qa_fix_render.py sheets <tmp> <repo>
import sys, os, re, math
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
REPO = Path(__file__).resolve().parents[4]
ART = REPO / 'art' / 'Farm_Processing'
ST = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
CHANGED = ['01', '03', '04', '06', '07', '08', '09', '12']
VIEWS = {'01': (-0.5, -1, 0.5), '02': (-0.3, -1, 0.4), '03': (-0.4, -1, 0.45), '04': (-0.55, -1, 0.45), '05': (-0.36, -1, 0.42),
         '06': (-0.5, -1, 0.6), '07': (-0.5, -1, 0.5), '08': (-0.45, -1, 0.35), '09': (-0.45, -1, 0.35), '10': (-0.62, -1, 0.46),
         '11': (0.48, -1, 0.4), '12': (-0.35, -1, 0.45)}
CROPS = [  # id, station, view, target, ortho width
    ('07_kettle', '07', (-0.5, -1, 0.5), (0.05, -0.05, 0.70), 0.95), ('07_arch', '07', (-0.5, -1, 0.4), (-0.02, -0.30, 0.22), 0.75),
    ('07_back', '07', (0.75, -0.65, 0.35), (0.15, 0.0, 0.35), 0.95), ('03_hoops', '03', (-0.4, -1, 0.3), (0.0, 0.0, 0.28), 0.62),
    ('03_lid', '03', (-0.4, -1, 0.6), (0.0, 0.0, 0.68), 0.55), ('08_trays', '08', (-0.45, -1, 0.55), (0.0, -0.1, 0.72), 0.80),
    ('08_caps', '08', (-0.45, -1, 0.35), (-0.25, -0.2, 1.30), 0.50), ('06_stones', '06', (-0.5, -1, 0.5), (0.0, 0.0, 0.55), 0.85),
    ('09_door', '09', (-0.45, -1, 0.3), (-0.05, -0.35, 0.75), 0.75), ('01_lid', '01', (-0.5, -1, 0.5), (-0.35, -0.25, 0.65), 0.85),
    ('04_works', '04', (-0.55, -1, 0.45), (0.0, -0.15, 0.75), 0.85), ('12_taps', '12', (-0.35, -1, 0.45), (0.05, -0.25, 0.65), 0.85)]

if args[0] == 'render':
    import bpy
    from mathutils import Vector, Matrix
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import station_render
    BEFORE, TMP = Path(args[1]), Path(args[2]); TMP.mkdir(parents=True, exist_ok=True)

    def load(path):
        """append one FBX into the current scene with its flat atlas from art/Textures (looked up by name)"""
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.fbx(filepath=str(path))
        tex = re.findall(rb'T_FarmProcessing_[A-Za-z0-9]+_BaseColor\.png', path.read_bytes())[0].decode()
        img = bpy.data.images.load(str(ART / 'Textures' / tex), check_existing=True)
        mat = bpy.data.materials.new('R'); mat.use_nodes = True; nt = mat.node_tree
        bsdf = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Closest'
        nt.links.new(tx.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.75; bsdf.inputs['Specular IOR Level'].default_value = 0.25
        new = [o for o in bpy.context.scene.objects if o not in before]
        for o in new:
            if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(mat)
        bpy.context.view_layer.update()
        return new

    def meshes(objs, lod):
        out = []
        for o in objs:
            if o.type != 'MESH': continue
            low = o.name.split('.0')[0].endswith(('_Low1', '_LOD1'))
            o.hide_render = low != lod
            if not o.hide_render: out.append(o)
        return out

    def path(root, cat, n):
        name = f'FMS_Workshop_{cat}_{n}.fbx'
        return root / cat / name if (root / cat / name).is_file() else root / name

    after = ART / 'Meshes'
    for n in ST:
        for tag, root, lod in (('lod0', after, False), ('old', BEFORE, True), ('new', after, True)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = meshes(load(path(root, 'STA', n)), lod)
            station_render.preview(objs, str(TMP / f'st_{n}_{tag}.png'), view=VIEWS[n], fill_h=0.92, fill_w=0.92, size=(640, 640), sun_e=3.3)
    for cid, n, view, target, width in CROPS:
        for tag, root, lod in (('lod0', after, False), ('old', BEFORE, True), ('new', after, True)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = meshes(load(path(root, 'STA', n)), lod)
            station_render.preview(objs, str(TMP / f'crop_{cid}_{tag}.png'), view=view, ortho=width, target=target, size=(560, 560), sun_e=3.3)
    # D1: the door from the front, from behind and from the side
    for tag, root in (('before', BEFORE), ('after', after)):
        for vid, view, target, width in (('front', (-0.35, -1, 0.15), (0, 0, 1.0), 2.15), ('back', (0.35, 1, 0.15), (0, 0, 1.0), 2.15),
                                         ('side', (-1, -0.02, 0.0), (0, -0.02, 1.0), 2.15), ('graze', (-1, -0.35, 0.1), (0.0, -0.05, 0.9), 1.15),
                                         ('top', (0.0, -0.01, 1.0), (0, -0.02, 1.0), 1.1)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = meshes(load(path(root, 'MOD', '09')), False)
            station_render.preview(objs, str(TMP / f'mod09_{vid}_{tag}.png'), view=view, ortho=width, target=target, size=(560, 760), sun_e=3.3)
    # D4: the smoking rack with its three hanging items, laid out as in CMP_07 (floor top 0.15)
    SEAT = {'before': (0.943, 0.943, 1.255), 'after': (1.001, 1.001, 1.219)}
    for tag, root in (('before', BEFORE), ('after', after)):
        for vid, view, target, width in (('front', (0.0, -1, 0.04), (0.0, 0.0, 1.20), 1.05), ('three', (-0.75, -1, 0.28), (0.0, 0.0, 1.18), 1.05),
                                         ('along', (-1, -0.16, 0.10), (-0.22, 0.0, 1.30), 0.42), ('below', (-0.45, -1, -0.45), (0.0, 0.0, 1.32), 0.62)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = []
            fur = load(path(root, 'FUR', '10')); [setattr(o, 'location', o.location + Vector((0, 0, 0.15))) for o in fur if o.parent is None]; objs += fur
            for (cat, n, x), h in zip((('PRD', '16', -0.224), ('PRD', '17', 0.226), ('TOL', '15', 0.0)), SEAT[tag]):
                it = load(path(root, cat, n))
                for o in it:
                    if o.parent is None: o.location = o.location + Vector((x, 0, h))
                objs += it
            bpy.context.view_layer.update()
            if vid == 'along':                                  # cut the left upright away so the loops can be seen along the rod
                for o in objs:
                    if o.type == 'MESH' and 'FUR_10' in o.name:
                        import bmesh
                        bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world
                        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (M @ v.co).x < -0.42], context='VERTS'); bm.to_mesh(o.data); bm.free()
            station_render.preview(meshes(objs, False), str(TMP / f'hang_{vid}_{tag}.png'), view=view, ortho=width, target=target, size=(640, 640), sun_e=3.3)
else:
    from PIL import Image, ImageDraw, ImageFont
    tmp, repo = Path(args[1]), Path(args[2]); qa = repo / 'AssetStore' / 'FarmProcessing' / 'QA' / 'Models' / 'qa_fix'
    qa.mkdir(parents=True, exist_ok=True)
    try: F = ImageFont.truetype('arial.ttf', 20)
    except OSError: F = ImageFont.load_default()
    img = lambda n: Image.open(tmp / n).convert('RGB')
    def sheet(out, title, cols, rows, cw, ch, lw=170):
        S = Image.new('RGB', (lw + cw * len(cols), 76 + ch * len(rows)), (244, 244, 246)); d = ImageDraw.Draw(S)
        d.text((12, 10), title, fill=(20, 20, 20), font=F)
        for i, c in enumerate(cols): d.text((lw + i * cw + 10, 44), c, fill=(20, 20, 20), font=F)
        for j, (label, names) in enumerate(rows):
            d.multiline_text((10, 76 + j * ch + ch // 2 - 20), label, fill=(40, 40, 40), font=F)
            for i, n in enumerate(names):
                if n is None: continue
                im = img(n); im.thumbnail((cw - 4, ch - 4), Image.LANCZOS); S.paste(im, (lw + i * cw + (cw - im.width) // 2, 76 + j * ch + (ch - im.height) // 2))
            d.line([(0, 76 + j * ch), (S.width, 76 + j * ch)], fill=(170, 170, 176))
        S.save(qa / out); print('sheet', qa / out, S.size)
    cols = ['LOD0', 'LOD1 before', 'LOD1 now']
    row = lambda n: (f'STA_{n}' + ('' if n in CHANGED else '\n(unchanged)'), [f'st_{n}_{t}.png' for t in ('lod0', 'old', 'new')])
    sheet('LOD_all_stations_1.png', 'LOD1 of all 12 stations (before = FBX in Assets, now = art/)', cols, [row(n) for n in ST[:6]], 640, 640)
    sheet('LOD_all_stations_2.png', 'LOD1 of all 12 stations (before = FBX in Assets, now = art/)', cols, [row(n) for n in ST[6:]], 640, 640)
    for part, group in ((1, CROPS[:6]), (2, CROPS[6:])):
        sheet(f'LOD_crops_{part}.png', 'LOD1 close-ups of the places that broke', cols,
              [(f'STA_{c[1]}\n{c[0].split("_", 1)[1]}', [f'crop_{c[0]}_{t}.png' for t in ('lod0', 'old', 'new')]) for c in group], 560, 560)
    # at the LOD switch: the station about a quarter of a 1080p screen high
    small = Image.new('RGB', (12 * 270, 2 * 270 + 40), (244, 244, 246)); d = ImageDraw.Draw(small)
    d.text((10, 8), 'At the LOD switch (270 px high): top LOD0, bottom LOD1 now', fill=(20, 20, 20), font=F)
    for i, n in enumerate(ST):
        for j, t in enumerate(('lod0', 'new')):
            small.paste(img(f'st_{n}_{t}.png').resize((270, 270), Image.LANCZOS), (i * 270, 40 + j * 270))
    small.save(qa / 'LOD_switch_size.png'); print('sheet', qa / 'LOD_switch_size.png', small.size)
    sheet('D1_MOD09_brace.png', 'D1  MOD_09 diagonal brace: before | after', ['before', 'after'],
          [(t, [f'mod09_{v}_before.png', f'mod09_{v}_after.png']) for v, t in
           (('front', 'front 3/4'), ('back', 'back 3/4'), ('side', 'side'), ('graze', 'grazing\nfront'), ('top', 'top'))], 560, 760)
    sheet('D4_hanging_items.png', 'D4  FUR_10 with PRD_16, TOL_15, PRD_17 (CMP_07 layout): before | after', ['before', 'after'],
          [(t, [f'hang_{v}_before.png', f'hang_{v}_after.png']) for v, t in
           (('front', 'front'), ('three', 'three\nquarter'), ('along', 'along the\nrod'), ('below', 'from\nbelow'))], 640, 640)
