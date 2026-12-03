# qa_verify.py - clean-scene FBX re-import check of all 12 stations (LOD0 + LOD1).
# STA-02/05/10/11: LOD1 authored in their build scripts. The other eight: _common/build_lod1_clean.py (their LOD0 is the
# untouched original, so its topology is only reported, not judged).
# Headless: blender --background --factory-startup --python qa_verify.py [-- <art dir> <report path>]
# Fails when a LOD1 is not the authored one recorded in <station>/lod_manifest.json (e.g. after Tools/blender/make_lod1.py).
import bpy, bmesh, os, sys, math, json
from pathlib import Path
from mathutils import Vector

REPO = Path(__file__).resolve().parents[4]
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ART = Path(args[0]) if args else REPO / 'art' / 'Farm_Processing'
OUT = Path(args[1]) if args else REPO / 'AssetStore' / 'FarmProcessing' / 'QA' / 'Models' / 'reimport_report.txt'
lines = []
def log(s=''):
    print(s); lines.append(s)

fails = 0
FOLDER = {'01': 'STA01_CheeseVat', '02': 'STA02_CheesePress', '03': 'STA03_ButterChurn', '04': 'STA04_FruitCrusher',
          '05': 'STA05_JuicePress', '06': 'STA06_HandMill', '07': 'STA07_JamKettle', '08': 'STA08_DryingRack',
          '09': 'STA09_BreadOven', '10': 'STA10_OilPress', '11': 'STA11_Smoker', '12': 'STA12_HoneyExtractor'}
REDESIGNED = ('02', '05', '10', '11')
for n in FOLDER:
    name = f'FMS_Workshop_STA_{n}'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(ART / 'Meshes' / (name + '.fbx')))
    bpy.context.view_layer.update()
    obs = list(bpy.context.scene.objects)
    root = [o for o in obs if o.parent is None]
    meshes = sorted((o for o in obs if o.type == 'MESH'), key=lambda o: o.name)
    log(f'=== {name}: roots {[r.name for r in root]} ({root[0].type}) loc {[round(x, 4) for x in root[0].location]} scale {[round(x, 4) for x in root[0].scale]}')
    tot = {False: 0, True: 0}; pts = {False: [], True: []}; bad = []; per = {}; boxes = {}; pivots = {}
    for o in meshes:
        lod = o.name.endswith('_Low1'); me = o.data
        t = sum(len(p.vertices) - 2 for p in me.polygons); tot[lod] += t
        w = [o.matrix_world @ v.co for v in me.vertices]; pts[lod] += w
        bm = bmesh.new(); bm.from_mesh(me)
        nm = sum(1 for e in bm.edges if not e.is_manifold); loose = sum(1 for v in bm.verts if not v.link_faces)
        deg = sum(1 for f in bm.faces if f.calc_area() < 1e-10); smooth = sum(1 for p in me.polygons if p.use_smooth)
        uv = bm.loops.layers.uv.active; cells = set(); off = 0
        for f in bm.faces:
            for lp in f.loops:
                u, v = lp[uv].uv; cu, cv = u * 4 - 0.5, v * 4 - 0.5
                if abs(cu - round(cu)) > 1e-3 or abs(cv - round(cv)) > 1e-3: off += 1
                cells.add((3 - round(cv)) * 4 + round(cu))
        bm.free()
        if o.parent != root[0] and (lod or n in REDESIGNED): bad.append((o.name, 'not a direct child'))
        if (nm or loose or deg or smooth or off) and (lod or n in REDESIGNED): bad.append((o.name, 'topology/uv', nm, loose, deg, smooth, off))
        per[o.name] = t
        boxes[o.name] = [(min(p[i] for p in w), max(p[i] for p in w)) for i in range(3)]; pivots[o.name] = o.matrix_world.translation.copy()
        if len(me.materials) != 1 or len(me.uv_layers) != 1: bad.append((o.name, 'materials/uv layers', len(me.materials), len(me.uv_layers)))
        pv = o.matrix_world.translation
        log(f'  {o.name:36s} tris {t:5d} pivot ({pv.x:+.4f}, {pv.y:+.4f}, {pv.z:+.4f}) scale {[round(s, 3) for s in o.matrix_world.to_scale()]}'
            f' nonmanifold {nm} loose {loose} degenerate {deg} smooth {smooth} uv-off-cell {off} cells {sorted(cells)}')
    for lod in (False, True):
        lo = [min(p[i] for p in pts[lod]) for i in range(3)]; hi = [max(p[i] for p in pts[lod]) for i in range(3)]
        log(f'  LOD{int(lod)} tris {tot[lod]} | dims X {hi[0]-lo[0]:.3f} Y {hi[1]-lo[1]:.3f} Z {hi[2]-lo[2]:.3f} | x {lo[0]:+.3f}..{hi[0]:+.3f} '
            f'y {lo[1]:+.3f}..{hi[1]:+.3f} z {lo[2]:+.4f}..{hi[2]:+.3f}')
        if abs(lo[2]) > 1e-3 and (lod or n in REDESIGNED): bad.append(('min z', lod, lo[2]))
    n0 = {o.name for o in meshes if not o.name.endswith('_Low1')}
    missing = sorted(p for p in n0 if p + '_Low1' not in {o.name for o in meshes})
    log(f'  LOD1 ratio {100 * tot[True] / tot[False]:.0f}% | parts without LOD1: {missing}')
    # authored LOD1: same pivot as its part, silhouette within a few cm, and exactly the mesh the build script wrote
    manifest = json.loads((REPO / '.work' / 'models' / 'Farm_Processing' / FOLDER[n] / 'lod_manifest.json').read_text(encoding='utf8'))
    worst = (0.0, '')
    for p in sorted(n0 - {m[:-5] for m in per if m.endswith('_Low1') and m[:-5] not in n0}):
        low = p + '_Low1'
        if low not in per: continue
        if (pivots[p] - pivots[low]).length > 1e-4: bad.append((low, 'pivot differs'))
        dev = max(abs(boxes[p][i][s] - boxes[low][i][s]) for i in range(3) for s in (0, 1))
        if dev > worst[0]: worst = (dev, p)
        key = p[len(name) + 1:]
        if manifest.get(key) != [per[p], per[low]]:
            bad.append((low, 'not the recorded LOD1 (was Tools/blender/make_lod1.py run on this asset?)', manifest.get(key), [per[p], per[low]]))
    log('  LOD1 per part ' + ', '.join(f'{p[len(name) + 1:]} {per[p]}->{per.get(p + "_Low1")}' for p in sorted(n0)))
    log(f'  LOD1 pivots equal to LOD0; largest per-part bounding-box difference {worst[0] * 1000:.1f} mm ({worst[1][len(name) + 1:]})')
    if worst[0] > 0.025: bad.append(('LOD1 bbox deviates', worst))
    mats = {m.name for o in meshes for m in o.data.materials}
    imgs = [(i.name, os.path.relpath(bpy.path.abspath(i.filepath), ART), os.path.isfile(bpy.path.abspath(i.filepath)), tuple(i.size))
            for i in bpy.data.images if i.type == 'IMAGE']
    log(f'  materials {sorted(mats)} | images {imgs}')
    if len(mats) != 1 or not imgs or not all(i[2] and i[3] == (256, 256) for i in imgs) or missing: bad.append(('material/texture/lod',))
    log(f'  RESULT {"PASS" if not bad else "FAIL " + str(bad)}')
    fails += bool(bad)
log(f'SUMMARY failed assets: {fails}')
OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text('\n'.join(lines) + '\n', encoding='utf8')
if fails: raise SystemExit(1)
