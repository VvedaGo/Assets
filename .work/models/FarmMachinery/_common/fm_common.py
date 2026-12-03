# fm_common.py - shared code of the reworked Farm Machinery models (2026-12-03, REWORK_LITE.md).
# Geometry is written in UNITY coordinates (x right, y up, z forward) and mapped to Blender as (-x, -z, y); the FBX
# export (-Z forward, Y up, baked) gives the design coordinates back in Unity.
# One run of a build script makes LOD0 and LOD1 (nodes "<part>_Low1", direct root children) - STORE-05 / STORE-06.
# Glass panes are separate nodes "<part>_Glass" with their own transparent material; the Unity step re-parents them under
# <part> and keeps them in both LOD levels.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TOOLS = os.path.join(REPO, 'Tools', 'blender')
ART = os.environ.get('PACK_ART') or os.path.join(REPO, 'art', 'FarmMachinery')
sys.path.insert(0, TOOLS)
sys.dont_write_bytecode = True
import pack_common as pc
from pack_shapes import *

PREFIX, ATLAS = 'FMS_Mach_', 'FarmMachinery_Red'
PAL_FM = list(PAL)
PAL_FM[10:16] = ['#2B2D31', '#474B51', '#7FA3B5', '#F4E3A1', '#E8913A', '#D8B65A']
TYRE, RUBBER, GLASS, LAMP, SIGNAL, GRAIN = range(10, 16)
GLASS_MAT = 'M_FarmMachinery_Glass'


def V(x, y, z): return Vector((x, y, z))
def to_blender(v): return Vector((-v[0], -v[2], v[1]))
def span(a, b): return (min(a, b), max(a, b))


# ---------------- primitives ----------------
def tbox(P, n, x0, x1, y0, y1, z0, z1, c=0.0, top=RED, side=RED_D, bot=RED_D, cham=None):
    """axis-aligned box, optional 45 deg chamfer on the four top edges; side may be callable(k): 0 back(-z) 1 +x 2 front 3 -x"""
    def R(y, d): return [V(x0 + d, y, z0 + d), V(x1 - d, y, z0 + d), V(x1 - d, y, z1 - d), V(x0 + d, y, z1 - d)]
    rings = [R(y0, 0), R(y1 - c, 0), R(y1, c)] if c > 0 else [R(y0, 0), R(y1, 0)]
    ch = top if cham is None else cham
    P.loft(n, rings, lambda j, k: (side(k) if callable(side) else side) if j == 0 else ch, bot, top)


def box(P, n, x0, x1, y0, y1, z0, z1, slot, top=None):
    """single-colour box; accepts the limits in any order"""
    x0, x1 = span(x0, x1); y0, y1 = span(y0, y1); z0, z1 = span(z0, z1)
    t = slot if top is None else top
    tbox(P, n, x0, x1, y0, y1, z0, z1, 0, t, slot, slot)


def rod(P, n, p0, p1, r, slot, cap=None, seg=8):
    a = Vector(p1) - Vector(p0)
    ref = (0, 1, 0) if abs(a.normalized().y) < 0.9 else (1, 0, 0)
    c = slot if cap is None else cap
    sweep(P, n, Vector(p0), Vector(p1), ngon(r, seg, math.pi / seg), [(0, 1, 0), (1, 1, 0)], slot, c, c, ref=ref)


def tube_path(P, n, pts, r, slot, seg=6):
    """bent tube: one rod per segment, joints overlap by r so the bend stays closed"""
    pts = [Vector(p) for p in pts]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; d = (b - a).normalized()
        rod(P, f'{n}{i}', a - d * (r * 0.6 if i else 0), b + d * (r * 0.6 if i < len(pts) - 2 else 0), r * (1.0 - 0.02 * (i % 2)), slot, slot, seg)


def ring_wheel(P, n, centre, axis, radius, thick, slot, seg=14):
    """torus with a square-ish section (steering wheel, hoops); axis = normal of the ring plane"""
    c = Vector(centre); a = Vector(axis).normalized()
    e1 = Vector((1, 0, 0)) if abs(a.x) < 0.9 else Vector((0, 1, 0)); e1 = (e1 - a * e1.dot(a)).normalized(); e2 = a.cross(e1)
    rings = []
    for i in range(seg):
        t = 2 * math.pi * i / seg; u = e1 * math.cos(t) + e2 * math.sin(t)
        rings.append([c + u * (radius + thick), c + u * radius + a * thick, c + u * (radius - thick), c + u * radius - a * thick])
    P.torus_loft(n, rings, slot)


def xprism(P, n, x0, x1, poly, slot, side=None):
    """polygon [(z, y)] extruded across X"""
    x0, x1 = span(x0, x1)
    P.loft(n, [[V(x0, y, z) for z, y in poly], [V(x1, y, z) for z, y in poly]], slot if side is None else side, slot, slot)


def xframe(P, n, x0, x1, outer, inner, slot):
    """picture frame: outer and inner polygons [(z, y)] with equal point counts, extruded across X"""
    x0, x1 = span(x0, x1)
    P.torus_loft(n, [[V(x0, y, z) for z, y in outer], [V(x1, y, z) for z, y in outer],
                     [V(x1, y, z) for z, y in inner], [V(x0, y, z) for z, y in inner]], slot)


def arch(P, n, cz, cy, r, th, xa, xb, angles, face=RED, edge=RED_D):
    """mudguard: chamfered plate swept over a wheel (centre z, y), inner radius r, thickness th, across X xa..xb"""
    pts = [V(0, cy + r * math.sin(math.radians(t)), cz + r * math.cos(math.radians(t))) for t in angles]
    s = 1 if xb > xa else -1
    sec = [(0, xa), (0, xb), (-th + 0.03, xb), (-th, xb - s * 0.03), (-th, xa)]
    sl = {0: edge, 1: edge, 2: face, 3: face, 4: edge}
    path_sweep(P, n, pts, (1, 0, 0), sec, lambda j, k: sl[k], edge)


# ---------------- tractor wheel (chevron tread, dished rim with bolt ring) ----------------
def wheel(P, centre, d, w, lugs, outer=-1, lug_h=0.09, lod=0, rim=CREAM, rim_d=CREAM_D):
    """spin axis X; outer face at centre.x + outer*w/2. The lowest lug face is flat at the bottom: ground = centre.y - d/2"""
    c = Vector(centre); R = d / 2; h = w / 2; o = outer; Rc = R - lug_h
    n = 18 if lod == 0 else 10
    def ring(x, r):
        rc = r / math.cos(math.pi / n)
        return [c + V(x, rc * math.cos(math.pi / n + 2 * math.pi * k / n), rc * math.sin(math.pi / n + 2 * math.pi * k / n)) for k in range(n)]
    if lod == 0:
        prof = [(o * 0.10 * h, 0.30 * R), (o * 0.34 * h, 0.52 * R), (o * 0.78 * h, 0.55 * R), (o * 0.92 * h, 0.60 * R),
                (o * 0.84 * h, 0.63 * R), (o * h, 0.76 * R), (o * 0.86 * h, Rc), (-o * 0.86 * h, Rc), (-o * h, 0.76 * R),
                (-o * 0.84 * h, 0.62 * R), (-o * 0.35 * h, 0.50 * R)]
        band = (rim_d, rim, rim, TYRE, TYRE, TYRE, TYRE, TYRE, TYRE, rim_d)
    else:
        prof = [(o * 0.30 * h, 0.50 * R), (o * 0.90 * h, 0.60 * R), (o * h, 0.76 * R), (o * 0.86 * h, Rc),
                (-o * 0.86 * h, Rc), (-o * h, 0.76 * R), (-o * 0.60 * h, 0.55 * R)]
        band = (rim, TYRE, TYRE, TYRE, TYRE, TYRE)
    P.loft('tyre', [ring(x, r) for x, r in prof], lambda j, k: band[j], rim_d, rim_d)
    # hub, cap and wheel bolts
    seg = 10 if lod == 0 else 6
    sweep(P, 'hub', c + V(o * 0.0 * h, 0, 0), c + V(o * (0.34 * h + 0.045), 0, 0), ngon(0.21 * R, seg, math.pi / seg),
          [(0, 1, 0), (0.75, 1, 0), (1, 0.62, 0)], rim_d, rim_d, rim, ref=(0, 1, 0))
    if lod == 0:
        for k in range(8):
            t = 2 * math.pi * (k + 0.5) / 8
            p = c + V(o * 0.30 * h, 0.37 * R * math.cos(t), 0.37 * R * math.sin(t))
            p = p - V(o * 0.17 * h, 0, 0)
            sweep(P, f'bolt{k}', p, p + V(o * (0.23 * h + 0.022), 0, 0), ngon(0.036 * R, 6, 0), [(0, 1, 0), (1, 0.8, 0)],
                  METAL_D, METAL_D, METAL, ref=(0, 1, 0))
    # chevron lugs: each half runs from near the middle of the tread out to an edge, swept back in angle
    count = lugs if lod == 0 else max(8, lugs // 2 + 2)
    pitch = 2 * math.pi / count
    tw = (0.105 if lod == 0 else 0.15) * R
    sweep_a = pitch * 0.42
    for side, phase in ((-1, 0.0), (1, 0.5)):
        for k in range(count):
            a = math.pi + pitch * (k + phase)
            def sect(x, ang):
                u = V(0, math.cos(ang), math.sin(ang)); t = V(0, -math.sin(ang), math.cos(ang))
                p = c + V(x, 0, 0)
                return [p + u * (Rc - 0.02) - t * tw, p + u * R - t * tw * 0.8, p + u * R + t * tw * 0.8, p + u * (Rc - 0.02) + t * tw]
            x_in, x_out = side * -0.10 * h, side * 0.97 * h
            ra, rb = sect(x_in, a), sect(x_out, a + sweep_a)
            if side < 0: ra, rb = rb, ra
            P.loft(f'lug{side}_{k}', [ra, rb], TYRE, TYRE, TYRE)


# ---------------- materials ----------------
def glass_material():
    m = bpy.data.materials.get(GLASS_MAT) or bpy.data.materials.new(GLASS_MAT)
    m.use_nodes = True; nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.30, 0.55, 0.68, 1)
    bsdf.inputs['Alpha'].default_value = 0.18
    bsdf.inputs['Roughness'].default_value = 0.08
    try: m.surface_render_method = 'BLENDED'
    except (AttributeError, TypeError): pass
    return m


# ---------------- scene assembly ----------------
class PartSpec:
    def __init__(self, part, pivot=(0, 0, 0), parent=None, glass=False):
        self.part, self.pivot, self.parent, self.glass = part, tuple(pivot), parent, glass


def new_scene(name):
    sc = bpy.context.scene
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.new(name); sc.collection.children.link(coll)
    return sc, coll


def assemble(name, lod0, lod1, empties, atlas_tex=f'T_{ATLAS}_BaseColor.png', pal=PAL_FM):
    """lod0 / lod1: lists of PartSpec (lod1 part names equal the lod0 names). empties: [(name, parent, unity pos)]."""
    sc, coll = new_scene(name)
    os.makedirs(os.path.join(ART, 'Textures'), exist_ok=True)
    img = pc.atlas_image(atlas_tex, os.path.join(ART, 'Textures', atlas_tex), pal)
    mat = pc.material(f'M_{ATLAS}', img)
    glass = glass_material() if any(s.glass for s in lod0) else None
    pts = [v.co for s in lod0 for v in s.part.bm.verts]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    print(f'DESIGN bbox x {lo[0]:.4f}..{hi[0]:.4f} (centre {(lo[0] + hi[0]) / 2:+.4f}) y {lo[1]:.4f}..{hi[1]:.4f} '
          f'z {lo[2]:.4f}..{hi[2]:.4f} (centre {(lo[2] + hi[2]) / 2:+.4f})')
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    obs, low = {}, {}
    pivots = {s.part.name: s.pivot for s in lod0}
    for specs, store, suffix in ((lod0, obs, ''), (lod1, low, '_Low1')):
        for s in specs:
            nm = s.part.name
            for v in s.part.bm.verts: v.co = to_blender(v.co)
            piv = to_blender(pivots[nm])
            print(f'-- {nm}{suffix}')
            ob = pc.to_object(s.part, '', coll, glass if s.glass else mat, piv, root)
            ob.name = nm + suffix; ob.data.name = nm + suffix; store[nm] = ob
    for s in lod0:                                    # nesting (location is parent-relative, no parent inverse)
        if s.parent:
            ob = obs[s.part.name]; ob.parent = obs[s.parent]; ob.location = to_blender(s.pivot) - to_blender(pivots[s.parent])
    made = {}
    for nm, parent, pos in empties:
        e = bpy.data.objects.new(nm, None); coll.objects.link(e); e.empty_display_type = 'ARROWS'; e.empty_display_size = 0.2
        if parent: e.parent = obs[parent]; e.location = to_blender(pos) - to_blender(pivots[parent])
        else: e.parent = root; e.location = to_blender(pos)
        made[nm] = e
    sc.view_layers[0].update()
    bpy.context.view_layer.update()
    return dict(name=name, sc=sc, coll=coll, root=root, img=img, mat=mat, obs=obs, low=low, empties=made)


def coplanar(o):
    n, sample = pc.coplanar_overlaps(o)
    me = o.data
    for a, b in sample[:6]:
        ca, cb = o.matrix_world @ me.polygons[a].center, o.matrix_world @ me.polygons[b].center
        print('     at', [round(-ca.x, 3), round(ca.z, 3), round(-ca.y, 3)], '/', [round(-cb.x, 3), round(cb.z, 3), round(-cb.y, 3)])


def report(m, budget=None):
    print('== LOD0'); t0 = pc.report(m['obs'])
    for o in m['obs'].values(): coplanar(o)
    print('== LOD1'); t1 = pc.report(m['low']) if m['low'] else 0
    for o in m['low'].values(): coplanar(o)
    print(f'LOD0 {t0} tris, LOD1 {t1} tris ({100 * t1 / t0:.0f} %)' + (f', budget {budget} {"OK" if t0 <= budget else "OVER"}' if budget else ''))
    for nm, e in m['empties'].items():
        t = e.matrix_world.translation
        print(f'  point {nm} (Unity) {[round(-t.x, 4), round(t.z, 4), round(-t.y, 4)]} parent {e.parent.name}')
    return t0, t1


def bvh(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); return t


def travel_check(m, part, axis, angles, against, note=''):
    """rotate <part> about its pivot by Unity angles (axis in Unity coordinates) and list intersecting face pairs"""
    ob = m['obs'][part]; ax = to_blender(Vector(axis)).normalized()
    rest = ob.rotation_euler.copy()
    for a in angles:
        ob.rotation_mode = 'XYZ'
        ob.rotation_euler = Matrix.Rotation(math.radians(-a), 3, ax).to_euler()      # Unity sign: to_blender mirrors handedness
        bpy.context.view_layer.update()
        movers = [ob] + [c for c in ob.children_recursive if c.type == 'MESH']
        hits = {}
        for mv in movers:
            t = bvh(mv)
            for other in against:
                pairs = t.overlap(bvh(m['obs'][other])); n = len(pairs)
                if n:
                    me = mv.data; cs = [mv.matrix_world @ me.polygons[i].center for i, _ in pairs]
                    lo = [min(c[k] for c in cs) for k in range(3)]; hi = [max(c[k] for c in cs) for k in range(3)]
                    hits[f'{mv.name}x{other}'] = f'{n} @ x {-hi[0]:.2f}..{-lo[0]:.2f} y {lo[2]:.2f}..{hi[2]:.2f} z {-hi[1]:.2f}..{-lo[1]:.2f}'
        print(f'  travel {part} {a:+.0f} deg {note}: {"clear" if not hits else hits}')
    ob.rotation_euler = rest; bpy.context.view_layer.update()


# ---------------- renders ----------------
REF_VIEW = (0.70, -0.70, 0.47)          # Blender direction target->camera: front-left three-quarter


def render(m, out, view_dir=REF_VIEW, fill_w=0.80, res=(960, 600), lens=70, lod=0, bg=(0xc7, 0xcc, 0xd3)):
    from bpy_extras.object_utils import world_to_camera_view
    sc = m['sc']; r = sc.render
    try: r.engine = 'BLENDER_EEVEE'
    except TypeError: r.engine = 'BLENDER_EEVEE_NEXT'
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.film_transparent = False; sc.view_settings.view_transform = 'Standard'
    for o in m['obs'].values(): o.hide_render = lod != 0 and o.data.materials[0].name != GLASS_MAT
    for o in m['low'].values(): o.hide_render = lod != 1 or o.data.materials[0].name == GLASS_MAT
    lin = lambda c: ((c / 255) / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4
    w = bpy.data.worlds.new('TMP_World'); w.use_nodes = True; nt = w.node_tree
    wout = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); bgn = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bgn.inputs['Color'].default_value = (lin(bg[0]), lin(bg[1]), lin(bg[2]), 1)
    amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs['Color'].default_value = (0.82, 0.86, 0.95, 1); amb.inputs['Strength'].default_value = 0.45
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(amb.outputs[0], mix.inputs[1])
    nt.links.new(bgn.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], wout.inputs['Surface'])
    sc.world = w
    made = []
    def sun(nm, rot, e, shadow=True, ang=10):
        ld = bpy.data.lights.new(nm, 'SUN'); ld.energy = e; ld.angle = math.radians(ang); ld.use_shadow = shadow
        ob = bpy.data.objects.new(nm, ld); ob.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(ob); made.append(ob)
    sun('TMP_Sun', (45, 0, -30), 3.4); sun('TMP_Fill', (70, 0, 160), 0.9, shadow=False)
    cd = bpy.data.cameras.new('TMP_Cam'); cd.lens = lens
    cam = bpy.data.objects.new('TMP_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; made.append(cam)
    pts = [o.matrix_world @ v.co for o in m['obs'].values() for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    target = Vector([(lo[i] + hi[i]) / 2 for i in range(3)]); dirv = Vector(view_dir).normalized()
    def place(dist):
        cam.location = target + dirv * dist
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.view_layers[0].update()
        xs = [world_to_camera_view(sc, cam, p) for p in pts]
        return min(p.x for p in xs), max(p.x for p in xs), min(p.y for p in xs), max(p.y for p in xs)
    cd.shift_x = cd.shift_y = 0.0; dist = 10.0
    for _ in range(25):
        x0, x1, y0, y1 = place(dist); dist *= max((x1 - x0) / fill_w, (y1 - y0) / 0.90)
    x0, x1, y0, y1 = place(dist)
    cd.shift_x = (x0 + x1) / 2 - 0.5; cd.shift_y = ((y0 + y1) / 2 - 0.5) * (res[1] / res[0])
    r.filepath = out; r.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    for ob in made: bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.worlds.remove(w)
    for o in list(m['obs'].values()) + list(m['low'].values()): o.hide_render = False
    print('render', out)


def check_renders(m, folder, tag):
    os.makedirs(folder, exist_ok=True)
    views = dict(ref=REF_VIEW, rear=(0.55, 0.85, 0.40), right=(-0.80, -0.50, 0.35), side=(1.0, 0.0, 0.06),
                 front=(0.0, -1.0, 0.12), top=(0.001, -0.15, 1.0))
    for k, d in views.items(): render(m, os.path.join(folder, f'{tag}_{k}.png'), d)
    if m['low']:
        render(m, os.path.join(folder, f'{tag}_lod0.png'), REF_VIEW, lod=0)
        render(m, os.path.join(folder, f'{tag}_lod1.png'), REF_VIEW, lod=1)


# ---------------- export + verify ----------------
def export(m):
    name = m['name']
    for sub in ('Meshes', 'Blend', 'Previews'): os.makedirs(os.path.join(ART, sub), exist_ok=True)
    fbx = os.path.join(ART, 'Meshes', name + '.fbx')
    pc.export(name, m['coll'], m['root'], fbx)
    pc.save_lib(os.path.join(ART, 'Blend', name + '.blend'), m['coll'], m['mat'], m['img'])
    render(m, os.path.join(ART, 'Previews', name + '_Preview.png'), REF_VIEW, 0.70, (1280, 800))
    verify(m, fbx)
    return fbx


def verify(m, fbx):
    """re-import the FBX and compare node set, parents, world positions and triangle counts with the source"""
    sc = m['sc']
    def snapshot(objs):
        out = {}
        for o in objs:
            key = o.name.split('.')[0]
            t = o.matrix_world.translation
            out[key] = (o.type, o.parent.name.split('.')[0] if o.parent else None, tuple(round(x, 3) for x in t),
                        sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else 0)
        return out
    src = snapshot(m['coll'].objects)
    for o in m['coll'].objects: o.name = 'SRC_' + o.name
    src = {k: (t, p, pos, n) for k, (t, p, pos, n) in src.items()}
    before = set(sc.objects)
    bpy.ops.import_scene.fbx(filepath=fbx)
    bpy.context.view_layer.update()
    new = [o for o in sc.objects if o not in before]
    got = snapshot(new)
    bad = []
    for k, v in src.items():
        g = got.get(k)
        if g is None: bad.append(f'{k}: missing'); continue
        if g[1] != v[1]: bad.append(f'{k}: parent {g[1]} != {v[1]}')
        if (Vector(g[2]) - Vector(v[2])).length > 0.002: bad.append(f'{k}: pos {g[2]} != {v[2]}')
        if g[3] != v[3]: bad.append(f'{k}: tris {g[3]} != {v[3]}')
    print(f'VERIFY {len(got)} nodes re-imported, {len(bad)} differences', bad[:20])
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    for o in m['coll'].objects: o.name = o.name[4:]
