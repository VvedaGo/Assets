# build_lod1_clean.py - LOD1 of the stations without an authored build-script LOD1 (STA-01/03/04/06/07/08/09/12).
# LOD0 comes unchanged from the library .blend; LOD1 is made by lod1_clean.py (no Decimate). Before anything is published the
# exported LOD0 is compared with the FBX currently in Assets (nodes, parents, pivots, triangles, vertices, UVs).
# Headless:  blender --background --factory-startup --python build_lod1_clean.py [-- 07 03 ...] [--dry <dir>]
# Do NOT run Tools/blender/make_lod1.py on these stations (it would bring the Decimate LOD1 back).
import bpy, bmesh, os, sys, json, shutil
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(REPO / 'Tools' / 'blender'))
import pack_common as pc
import lod1_clean as lc

ART = REPO / 'art' / 'Farm_Processing'
ASSETS = REPO / 'Assets' / 'FarmProcessing' / 'Art'          # read only: the LOD0 reference
FOLDERS = {'01': 'STA01_CheeseVat', '03': 'STA03_ButterChurn', '04': 'STA04_FruitCrusher', '06': 'STA06_HandMill',
           '07': 'STA07_JamKettle', '08': 'STA08_DryingRack', '09': 'STA09_BreadOven', '12': 'STA12_HoneyExtractor'}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DRY = Path(args[args.index('--dry') + 1]) if '--dry' in args else None
IDS = [a for a in args if a in FOLDERS] or list(FOLDERS)

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

def snapshot(fbx):
    """LOD0 of an FBX: {node: (parent, pivot, triangle count, vertices, sorted uvs)}"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx)); bpy.context.view_layer.update()
    out = {}
    for o in bpy.context.scene.objects:
        name = o.name.split('.0')[0]
        if name.endswith(('_Low1', '_LOD1')): continue
        parent = o.parent.name.split('.0')[0] if o.parent else None
        piv = o.matrix_world.translation.copy()
        if o.type != 'MESH': out[name] = (parent, piv, 0, [], []); continue
        uv = sorted(tuple(round(x, 3) for x in d.uv) for d in o.data.uv_layers.active.data)
        out[name] = (parent, piv, tris(o), [o.matrix_world @ v.co for v in o.data.vertices], uv)
    return out

def lod0_difference(a, b):
    if sorted(a) != sorted(b): return f'nodes {sorted(set(a) ^ set(b))}'
    for k in a:
        pa, va, na, xa, ua = a[k]; pb, vb, nb, xb, ub = b[k]
        if pa != pb or (va - vb).length > 2e-4: return f'{k}: parent / pivot'
        if na != nb or ua != ub: return f'{k}: triangles {na} / {nb} or UVs'
        if xa:
            for p, q in ((xa, xb), (xb, xa)):
                grid = {}
                for v in q: grid.setdefault(tuple(int(round(c * 1000)) for c in v), []).append(v)
                for v in p:
                    c = tuple(int(round(x * 1000)) for x in v)
                    if not any((w - v).length < 3e-4 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                               for w in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ())): return f'{k}: a vertex moved'
    return None

failed = []
for n in IDS:
    name = f'FMS_Workshop_STA_{n}'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(ART / 'Blend' / (name + '.blend')), link=False) as (src, dst): dst.collections = [name]
    coll = dst.collections[0]; bpy.context.scene.collection.children.link(coll); bpy.context.view_layer.update()
    root = next(o for o in coll.objects if o.type == 'EMPTY' and o.parent is None)
    for o in [o for o in coll.objects if o.name.endswith(('_Low1', '_LOD1'))]: bpy.data.objects.remove(o, do_unlink=True)
    parts = sorted((o for o in coll.objects if o.type == 'MESH'), key=lambda o: o.name)
    # the texture reference must be the existing atlas; it is never rewritten
    tex = f'T_FarmProcessing_STA{n}_BaseColor.png'; png = ART / 'Textures' / tex
    assert png.read_bytes() == (ASSETS / 'Textures' / tex).read_bytes(), f'{tex}: art/ and Assets/ atlases differ'
    for img in bpy.data.images:
        if img.name.startswith('T_'): img.filepath_raw = str(png); img.filepath = str(png); img.reload()
    problems = []; rows = {}
    for p in parts:
        context = [([q.matrix_world @ v.co - p.matrix_world.translation for v in q.data.vertices], [list(f.vertices) for f in q.data.polygons])
                   for q in parts if q != p]
        me = lc.simplify(p.data, context=context)
        me.name = p.name + '_Low1'
        nm, loose, deg, count = lc.health(me)
        if nm or loose or deg: problems.append((p.name, 'topology', nm, loose, deg))
        d = lc.deviation(p.data, me)
        if max(d) > 0.025: problems.append((p.name, 'deviation', d))
        ob = bpy.data.objects.new(p.name + '_Low1', me); coll.objects.link(ob)
        ob.parent = root; bpy.context.view_layer.update(); ob.matrix_world = p.matrix_world.copy()    # direct child of the root
        rows[p.name[len(name) + 1:]] = [tris(p), count]
        print(f'  {p.name}: LOD0 {tris(p)} -> LOD1 {count} | non-manifold {nm} loose {loose} degenerate {deg} | deviation {d[0] * 1000:.1f} / {d[1] * 1000:.1f} mm')
    t0 = sum(v[0] for v in rows.values()); t1 = sum(v[1] for v in rows.values())
    stage = (DRY or ART / '.staging') / name; fbm = stage / (name + '.fbm'); fbm.mkdir(parents=True, exist_ok=True)
    fbx = stage / (name + '.fbx')
    bpy.context.view_layer.update()
    pc.export(name, coll, root, str(fbx))
    shutil.copyfile(png, fbm / tex)
    new = snapshot(fbx)
    diff = lod0_difference(snapshot(ASSETS / 'Models' / 'STA' / (name + '.fbx')), new)
    if diff: problems.append(('LOD0 differs from Assets', diff))
    print(f'LOD1 {name}: {t1} / LOD0 {t0} = {100 * t1 / t0:.0f}% | LOD0 identical to Assets: {diff is None} | problems {problems}')
    if problems: failed.append((name, problems)); continue
    if DRY: continue
    final_fbm = ART / 'Meshes' / (name + '.fbm'); final_fbm.mkdir(parents=True, exist_ok=True)
    if not (final_fbm / tex).is_file() or (final_fbm / tex).read_bytes() != (fbm / tex).read_bytes(): os.replace(fbm / tex, final_fbm / tex)
    os.replace(fbx, ART / 'Meshes' / (name + '.fbx')); print('published', ART / 'Meshes' / (name + '.fbx'))
    shutil.rmtree(stage, ignore_errors=True)
    (HERE.parent / FOLDERS[n] / 'lod_manifest.json').write_text(json.dumps(rows, indent=1) + '\n', encoding='utf8')
if not DRY:
    try: os.rmdir(ART / '.staging')
    except OSError: pass
if failed: raise SystemExit(f'failed: {failed}')
