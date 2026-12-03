# station_kit.py - shared runner for the redesigned presses STA-02 / STA-05 / STA-10 (2026-12-03).
# Headless only:  blender --background --factory-startup --python <build_xxx.py>
# All paths are derived from this file's location, so everything is written inside the current worktree.
# Geometry core (Part, sweeps, export, verify, ...) comes from Tools/blender/pack_common.py (read-only).
import bpy, bmesh, math, os, sys, shutil, json
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True        # Tools/ is shared: do not drop __pycache__ into it
REPO = Path(__file__).resolve().parents[4]
ART = str(REPO / 'art' / 'Farm_Processing')
sys.path.insert(0, str(REPO / 'Tools' / 'blender'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pack_common as pc
from pack_common import Part, ngon, chamf_rect, sweep, zprism, rect_prism
import station_render

# cells 0-12 are the shared pack layout (mergeable atlases); cells 13-15 are per station
BASE_PAL = ['#B5835A', '#7A5233', '#9C6B44', '#F2E6C9',
            '#DCC9A0', '#C8473B', '#A8372E', '#8E959B',
            '#6E757B', '#A9AFB4', '#C7B288', '#5A3C26', '#EADAB4']
WOOD, WOOD_D, WOOD_M, CREAM, CREAM_D, RED, RED_D, METAL, METAL_D, METAL_L, CREAM_IN, WOOD_DD, CREAM_B, X13, X14, X15 = range(16)

# ---------------- shapes ----------------
def box(P, name, x0, x1, y0, y1, z0, z1, side=WOOD, top=None, ch=0.008, ground=False):
    """chamfered box (vertical edges and top/bottom edges)"""
    top = side if top is None else top
    w, d = x1 - x0, y1 - y0
    c = min(ch, 0.3 * min(w, d)); e = min(ch * 0.8, 0.3 * (z1 - z0))
    zs = [(z0, e), (z0 + e, 0), (z1 - e, 0), (z1, e)]
    return rect_prism(P, name, (x0 + x1) / 2, (y0 + y1) / 2, w, d, c, zs,
                      lambda j, k: top if j == 2 else side, side, top, ground=ground)

def slab(P, name, x0, x1, y0, y1, z0, z1, slot, top=None, ch=0.0, ground=False):
    """cheap box for small hardware: 12 tris, or 20 tris with a top chamfer"""
    top = slot if top is None else top
    def ring(z, d): return [Vector(v) for v in ((x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z))]
    rings = [ring(z0, 0), ring(z1 - ch, 0), ring(z1, ch)] if ch else [ring(z0, 0), ring(z1, 0)]
    return P.loft(name, rings, (lambda j, k: top if j == 1 else slot), slot, top, ground=ground)

def beam(P, name, p0, p1, w, h, slot, ch=0.008, ref=(0, 0, 1), cap=None, end=0.0, scale1=1.0):
    """square timber along p0->p1; w measured across ref, h along ref"""
    cap = slot if cap is None else cap
    L = (Vector(p1) - Vector(p0)).length
    spec = [(0, 1, end), (end / L, 1, 0), (1 - end / L, scale1, 0), (1, scale1, end)] if end else [(0, 1, 0), (1, scale1, 0)]
    return sweep(P, name, p0, p1, chamf_rect(h, w, ch), spec, slot, cap, cap, ref=ref)

def leg(P, foot, top, w_foot, w_top, slot=WOOD, side2=WOOD_M):
    """splayed tapered square leg with a flat foot on z=0"""
    k = w_top / w_foot
    return sweep(P, 'leg', foot, top, chamf_rect(w_foot, w_foot, 0.012), [(0.0, 1.0, 0.0), (1.0, k, 0.0)],
                 slot, side2, slot, flat0=True, ground=True)

# ---------------- chamfer-free primitives for the authored LOD1 parts ----------------
def lbeam(P, name, p0, p1, w, h, slot, cap=None, ref=(0, 0, 1)):
    """square timber without chamfers (12 tris); same arguments as beam(): w across ref, h along ref"""
    cap = slot if cap is None else cap
    prof = [(h / 2, -w / 2), (h / 2, w / 2), (-h / 2, w / 2), (-h / 2, -w / 2)]
    return sweep(P, name, p0, p1, prof, [(0, 1, 0), (1, 1, 0)], slot, cap, cap, ref=ref)

def lleg(P, foot, top, w_foot, w_top, slot=WOOD):
    h = w_foot / 2
    return sweep(P, 'leg', foot, top, [(h, -h), (h, h), (-h, h), (-h, -h)], [(0.0, 1.0, 0.0), (1.0, w_top / w_foot, 0.0)],
                 slot, slot, slot, flat0=True, ground=True)

def rod(P, name, p0, p1, r, slot, cap=None, n=8, r1=None, ch=0.0, ref=None):
    """n-gon cylinder / cone along p0->p1 (radius r -> r1) with optional end chamfers"""
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; cap = slot if cap is None else cap
    if ref is None: ref = (0, 0, 1) if abs((p1 - p0).normalized().z) < 0.9 else (1, 0, 0)
    k = 1.0 if r1 is None else r1 / r
    spec = [(0, 1, ch), (ch / L, 1, 0), (1 - ch / L, k, 0), (1, k, ch)] if ch else [(0, 1, 0), (1, k, 0)]
    return sweep(P, name, p0, p1, ngon(r, n, math.pi / n), spec, slot, cap, cap, ref=ref)

def axis_frame(axis):
    return {'x': (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
            'y': (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))),
            'z': (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0)))}[axis]

def revolve(P, name, prof, n, side, axis='z', c=(0, 0, 0), cap0=None, cap1=None, closed=False, phase=0.5, ground=False):
    """solid of revolution. prof [(t, apothem)], t along the axis from c. closed=True -> the profile is a closed loop (hollow part)"""
    a, u, v = axis_frame(axis); c = Vector(c); rings = []
    for t, apo in prof:
        r = apo / math.cos(math.pi / n)
        rings.append([c + a * t + u * (r * math.cos(2 * math.pi * (k + phase) / n)) + v * (r * math.sin(2 * math.pi * (k + phase) / n))
                      for k in range(n)])
    if closed: return P.torus_loft(name, rings, side)
    return P.loft(name, rings, side, cap0, cap1, ground=ground)

def annulus(P, name, z0, z1, ro, ri, n, side, top=None, c=(0, 0), ch=0.0, phase=0.5):
    """flat ring with a through hole (closed manifold)"""
    top = side if top is None else top
    prof = [(z0, ro)] + ([(z1 - ch, ro), (z1, ro - ch)] if ch else [(z1, ro)]) + [(z1, ri), (z0, ri)]
    tops = (1, 2) if ch else (1,)
    return revolve(P, name, prof, n, lambda j, k: top if j in tops else side, c=(c[0], c[1], 0), closed=True, phase=phase)

def extrude(P, name, poly, y0, y1, side, cap=None, axis='y'):
    """prism of a CCW 2D outline extruded along Y (outline in XZ) or along X (outline in YZ)"""
    cap = side if cap is None else cap
    if axis == 'y': rings = [[Vector((x, y, z)) for x, z in poly] for y in (y0, y1)]
    else: rings = [[Vector((x, y, z)) for y, z in poly] for x in (y0, y1)]
    return P.loft(name, rings, side, cap, cap)

def blob(P, name, c, rx, ry, rz, slot, rot=0.0, tilt=0.0, kind='gem', n=6):
    """tiny faceted solid (seed / fruit chunk): bipyramid on a hexagonal equator, 12 tris
    (an 8-tri octahedron collapses to non-manifold slivers in the 50 % LOD1 decimation)"""
    c = Vector(c)
    M = Matrix.Rotation(rot, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X')
    eq = ([(rx, 0), (rx * .5, ry * .87), (-rx * .5, ry * .87), (-rx, 0), (-rx * .5, -ry * .87), (rx * .5, -ry * .87)] if kind == 'gem'
          else [(rx, ry * .45), (rx * .15, ry), (-rx * .75, ry * .8), (-rx, -ry * .35), (-rx * .2, -ry), (rx * .7, -ry * .75)])
    if n == 4: eq = [(rx, 0), (0, ry), (-rx, 0), (0, -ry)]                 # authored LOD1: octahedron, 8 tris
    bm = P.bm
    top = bm.verts.new(c + M @ Vector((0, 0, rz))); bot = bm.verts.new(c + M @ Vector((0, 0, -rz)))
    R = [bm.verts.new(c + M @ Vector((x, y, 0))) for x, y in eq]
    faces = []; n = len(R)
    for i in range(n):
        faces.append(P.face([R[i], R[(i + 1) % n], top], slot)); faces.append(P.face([R[(i + 1) % n], R[i], bot], slot))
    P.comp.append((name, faces, False))

def apple(P, name, c, r, slot, stem=WOOD_DD, leaf=None, ground=False):
    """whole apple: 8-gon revolution with dimples, short stem (one closed shell, survives LOD1 decimation)"""
    c = Vector(c); z0 = -r * 0.86
    prof = [(z0, r * .45), (z0 + r * .25, r * .84), (r * .05, r), (r * .52, r * .84), (r * .74, r * .30),
            (r * .72, r * .09), (r * 1.20, r * .08)]
    revolve(P, name, prof, 8, lambda j, k: stem if j >= 5 else slot, c=c, cap0=slot, cap1=stem, ground=ground)

# ---------------- asset ----------------
class Station:
    def __init__(self, name, short, pal_extra, folder):
        self.folder = str(folder); self.name = name; self.tex = f'T_FarmProcessing_{short}_BaseColor.png'; self.mat = f'M_FarmProcessing_{short}'
        self.pal = BASE_PAL + list(pal_extra); self.parts = []; self.comps = []; self.errors = []
        self.parts1 = []; self.comps1 = []; self.obs1 = {}

    def add(self, P, pivot=(0, 0, 0), mirror_skip=None):
        self.parts.append((P, Vector(pivot), mirror_skip))
        return P

    def add_lod1(self, P):
        """authored LOD1 of the part with the same name: it gets the same pivot and is exported as '<part>_Low1'"""
        self.parts1.append(P); return P

    def _record(self, P, into):
        P.bm.verts.index_update()
        bmesh.ops.recalc_face_normals(P.bm, faces=P.bm.faces)
        for ci, (cname, faces, ground) in enumerate(P.comp):
            vmap = {}; verts = []; polys = []
            for f in faces:
                poly = []
                for v in f.verts:
                    if v not in vmap: vmap[v] = len(verts); verts.append(v.co.copy())
                    poly.append(vmap[v])
                polys.append(poly)
            into.append(dict(part=P.name, comp=cname, i=ci, verts=verts, polys=polys))

    def _object(self, P, pivot, coll, mat, root):
        res = pc.comp_checks(P, tuple(n for n, _, _ in P.comp))          # mirror check is not meaningful on these asymmetric machines
        if res['nonmanifold'] or res['loose'] or res['degenerate']: self.errors.append((P.name, res))
        saved = pc.comp_checks; pc.comp_checks = lambda *a, **k: None
        try: o = pc.to_object(P, self.name, coll, mat, pivot, root)
        finally: pc.comp_checks = saved
        tri = bmesh.new(); tri.from_mesh(o.data); bmesh.ops.triangulate(tri, faces=tri.faces)
        n = sum(1 for f in tri.faces if f.calc_area() < 1e-10); tri.free()
        if n: self.errors.append(('degenerate triangles', o.name, n))
        return o

    def _atlas(self):
        """atlas written next to its final place and swapped in only when it changed"""
        stage = os.path.join(ART, '.staging', self.name); os.makedirs(stage, exist_ok=True)
        tmp = os.path.join(stage, self.tex); final = os.path.join(ART, 'Textures', self.tex)
        img = pc.atlas_image(self.tex, tmp, self.pal)
        if not os.path.isfile(final) or Path(final).read_bytes() != Path(tmp).read_bytes(): os.replace(tmp, final)
        img.filepath_raw = final; img.filepath = final; img.reload()
        return img

    def build(self, budget):
        coll = pc.clear_collection(self.name)
        bpy.context.window.scene = bpy.data.scenes[self.name + '_Build']
        img = self._atlas(); mat = pc.material(self.mat, img)
        root = bpy.data.objects.new(self.name, None); root.empty_display_size = 0.3; coll.objects.link(root)
        obs = {}
        for P, piv, _ in self.parts: self._record(P, self.comps)
        for P, piv, _ in self.parts: obs[P.name] = self._object(P, piv, coll, mat, root)
        bpy.context.view_layer.update()
        total = pc.report(obs)
        if not budget[0] <= total <= budget[1]: self.errors.append(('budget', total, budget))
        # authored LOD1: one simplified mesh per LOD0 part, same pivot, direct child of the root
        pivots = {P.name: piv for P, piv, _ in self.parts}
        missing = sorted(set(pivots) ^ {P.name for P in self.parts1})
        if missing: self.errors.append(('LOD1 parts do not match LOD0 parts', missing))
        for P in self.parts1: self._record(P, self.comps1)
        for P in self.parts1:
            base = P.name; P.name = base + '_Low1'
            self.obs1[base] = self._object(P, pivots[base], coll, mat, root)
        bpy.context.view_layer.update()
        tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
        self.total1 = sum(tris(o) for o in self.obs1.values())
        print(f'LOD1 (authored) {self.total1} / LOD0 {total} = {100 * self.total1 / total:.0f}% | '
              + ', '.join(f'{k} {tris(obs[k])}->{tris(self.obs1[k])}' for k in obs if k in self.obs1))
        if not 0.40 <= self.total1 / total <= 0.60: self.errors.append(('LOD1 ratio', self.total1, total))
        self.coll, self.root, self.obs, self.img, self.material, self.total = coll, root, obs, img, mat, total
        return obs

    # ---- every component must reach the ground through touching/intersecting components ----
    def connectivity(self, tol=0.0016):
        self._connectivity('LOD0', self.comps, tol)
        if self.comps1: self._connectivity('LOD1', self.comps1, 0.0025)

    def _connectivity(self, lod, cs, tol):
        trees = [BVHTree.FromPolygons(c['verts'], c['polys']) for c in cs]
        box_ = [([min(v[i] for v in c['verts']) - tol for i in range(3)], [max(v[i] for v in c['verts']) + tol for i in range(3)]) for c in cs]
        adj = [[] for _ in cs]
        for a in range(len(cs)):
            for b in range(a + 1, len(cs)):
                if any(box_[a][0][i] > box_[b][1][i] or box_[b][0][i] > box_[a][1][i] for i in range(3)): continue
                hit = bool(trees[a].overlap(trees[b]))
                if not hit: hit = any(trees[b].find_nearest(v, tol)[0] is not None for v in cs[a]['verts'])
                if not hit: hit = any(trees[a].find_nearest(v, tol)[0] is not None for v in cs[b]['verts'])
                if hit: adj[a].append(b); adj[b].append(a)
        todo = [i for i, c in enumerate(cs) if min(v.z for v in c['verts']) < 1e-4]; seen = set(todo)
        while todo:
            i = todo.pop()
            for j in adj[i]:
                if j not in seen: seen.add(j); todo.append(j)
        floating = sorted({f"{cs[i]['part']}.{cs[i]['comp']}#{cs[i]['i']}" for i in range(len(cs)) if i not in seen})
        print(f'CONNECTIVITY {lod} components {len(cs)} floating {len(floating)} {floating[:20]}')
        if floating: self.errors.append(('floating', lod, floating))

    # ---- motion: transform moving parts and report intersecting component pairs ----
    def motion(self, title, poses, allowed):
        self._motion(title + ' LOD0', self.comps, poses, allowed)
        if self.comps1: self._motion(title + ' LOD1', self.comps1, poses, allowed)

    def _motion(self, title, comps, poses, allowed):
        """poses: [(label, {part: Matrix4 applied to the rest-pose world coords})]; allowed: set of ('Part.comp', 'Part.comp')
        pairs that intersect by design (pin in its hole, nut on its thread...). Any other intersection is an error."""
        allowed = {frozenset(p) for p in allowed}
        bad_total = 0; seen_allowed = set()
        for label, tf in poses:
            moved = {}
            def world(c):
                M = tf.get(c['part']); return [M @ v for v in c['verts']] if M else c['verts']
            geo = [(c, world(c)) for c in comps]
            trees = [BVHTree.FromPolygons(w, c['polys']) for c, w in geo]
            bb = [([min(v[i] for v in w) for i in range(3)], [max(v[i] for v in w) for i in range(3)]) for c, w in geo]
            bad = {}
            for a, (ca, wa) in enumerate(geo):
                if ca['part'] not in tf: continue
                for b, (cb, wb) in enumerate(geo):
                    if cb['part'] == ca['part'] or (cb['part'] in tf and b < a): continue
                    if any(bb[a][0][i] > bb[b][1][i] - 2e-5 or bb[b][0][i] > bb[a][1][i] - 2e-5 for i in range(3)): continue
                    n = len(trees[a].overlap(trees[b]))
                    if not n: continue
                    key = (f"{ca['part']}.{ca['comp']}", f"{cb['part']}.{cb['comp']}")
                    if frozenset(key) in allowed: seen_allowed.add(key); continue
                    bad[key] = bad.get(key, 0) + n
            low = min((min(v.z for v in w) for c, w in geo if c['part'] in tf), default=0)
            if low < -1e-4: bad[('ground', label)] = round(low, 4)
            bad_total += len(bad)
            print(f'MOTION {title} [{label}]: unexpected intersections {len(bad)} {sorted(bad.items())[:12]} | lowest moving point z {low:.3f}')
        print(f'MOTION {title}: designed contacts seen {sorted(seen_allowed)}')
        if bad_total: self.errors.append(('motion', title, bad_total))

    def coplanar(self):
        """z-fighting candidates inside each part (coplanar overlapping faces that share no vertex)"""
        for o in list(self.obs.values()) + list(self.obs1.values()):
            n, sample = pc.coplanar_overlaps(o)
            if n:
                self.errors.append(('coplanar', o.name, n))
                me = o.data; piv = o.matrix_world.translation
                for i, j in sample[:6]:
                    print('    coplanar at', [self._comp_at(o, me.polygons[i].center + piv), self._comp_at(o, me.polygons[j].center + piv)],
                          [round(x, 3) for x in me.polygons[i].center + piv])

    def _comp_at(self, o, p):
        part = o.name[len(self.name) + 1:]; best = (1e9, '')
        comps = self.comps1 if part.endswith('_Low1') else self.comps
        part = part.replace('_Low1', '')
        for c in comps:
            if c['part'] != part: continue
            d = BVHTree.FromPolygons(c['verts'], c['polys']).find_nearest(p)[3]
            if d is not None and d < best[0]: best = (d, f"{c['comp']}#{c['i']}")
        return best[1]

    def tri_table(self):
        t = {}
        for c in self.comps: t[(c['part'], c['comp'])] = t.get((c['part'], c['comp']), 0) + sum(len(p) - 2 for p in c['polys'])
        for k, v in sorted(t.items(), key=lambda kv: -kv[1]): print(f'    {k[0]}.{k[1]}: {v}')

    def finish(self, preview, strict=True):
        """export LOD0 + authored LOD1 into a staging folder, verify there, then swap every file into art/ atomically"""
        print('ERRORS', self.errors)
        if self.errors and strict: raise SystemExit(f'{self.name}: checks failed, nothing exported: {self.errors}')
        stage = os.path.join(ART, '.staging', self.name); fbm = os.path.join(stage, self.name + '.fbm'); os.makedirs(fbm, exist_ok=True)
        fbx = os.path.join(stage, self.name + '.fbx')
        pc.export(self.name, self.coll, self.root, fbx)
        shutil.copyfile(os.path.join(ART, 'Textures', self.tex), os.path.join(fbm, self.tex))
        pc.verify(fbx)
        for o in self.obs1.values(): o.hide_render = True; o.hide_viewport = True      # LOD1 stays hidden in the library .blend
        blend = os.path.join(stage, self.name + '.blend')
        pc.save_lib(blend, self.coll, self.material, self.img)
        png = os.path.join(stage, self.name + '_Preview.png')
        station_render.preview(list(self.obs.values()), png, **preview)
        final_fbm = os.path.join(ART, 'Meshes', self.name + '.fbm'); os.makedirs(final_fbm, exist_ok=True)
        for src, dst in ((os.path.join(fbm, self.tex), os.path.join(final_fbm, self.tex)),
                         (fbx, os.path.join(ART, 'Meshes', self.name + '.fbx')),
                         (blend, os.path.join(ART, 'Blend', self.name + '.blend')),
                         (png, os.path.join(ART, 'Previews', self.name + '_Preview.png'))):
            os.replace(src, dst); print('published', dst)
        shutil.rmtree(stage, ignore_errors=True)
        try: os.rmdir(os.path.join(ART, '.staging'))
        except OSError: pass
        tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
        manifest = {k: [tris(self.obs[k]), tris(self.obs1[k])] for k in self.obs if k in self.obs1}
        Path(self.folder, 'lod_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n', encoding='utf8')
        print('DONE', self.name, 'tris LOD0', self.total, 'LOD1', self.total1)
