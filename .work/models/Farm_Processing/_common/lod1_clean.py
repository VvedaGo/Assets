# lod1_clean.py - rule-based, colour-safe LOD1 for the flat-palette stations (replaces Tools/blender/make_lod1.py for them).
# It never collapses across a colour border or moves a large face off its plane:
#   1. merge coplanar triangles of the same palette cell back into polygons;
#   2. remove chamfers: collapse a short edge only if one point satisfies the planes of all neighbouring LARGE faces
#      (the sharp corner the chamfer was cut from). Parallel or opposite skins (hoop thickness, lips, thin walls) never
#      qualify, and a chamfer that forms a visible joint with a flush neighbour (slabs, millstones) is kept;
#   3. drop intermediate rings of smooth lofts (same colour on both sides, deviation of a few mm);
#   4. small round parts (bolt heads, rivets) lose the head chamfer and become a plain hexagonal plug of the same colour;
#   5. flat band rings (barrel hoops) get a triangular section (the hidden inner wall collapses into one loop).
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

EDGE_MAX = 0.026          # longest edge treated as a chamfer
PLANE_TOL = 0.0012        # a merged corner has to lie this close to every large neighbouring plane
SMALL = 0.095             # round components no larger than this (any axis) are treated as bolt heads
RING_TOL = 0.0045         # deviation introduced by removing a ring of a smooth loft: this ...
RING_REL = 0.018          # ... or this fraction of the component's middle dimension, whichever is larger,
RING_CAP = 0.013          # ... but never more than this
JOINT_AREA = 0.011        # m2: smallest face whose flush neighbour counts as a visible joint

def uniq(items):
    """unique BMesh elements in first-seen order (a set would iterate by memory address: different result every run)"""
    return list(dict.fromkeys(items))

def islands(bm):
    bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v in seen: continue
        stack = [v]; seen.add(v); comp = []
        while stack:
            a = stack.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); stack.append(b)
        out.append(comp)
    return out

def width(f):
    longest = max(e.calc_length() for e in f.edges)
    return f.calc_area() / longest if longest > 1e-9 else 0.0

def planarity(f):
    n = f.normal; c = f.calc_center_median()
    return max(abs((v.co - c).dot(n)) for v in f.verts)

def merge_coplanar(bm, col):
    """join neighbouring faces of the same colour that lie in one plane. Only regions with exactly one border loop are
    joined: dissolving a ring-shaped region (a rim around an opening) would put a lid over it."""
    bm.normal_update(); seen = set(); regions = []
    for f in bm.faces:
        if f in seen: continue
        region = [f]; seen.add(f); stack = [f]
        while stack:
            g = stack.pop()
            for e in g.edges:
                if len(e.link_faces) != 2: continue
                h = e.link_faces[0] if e.link_faces[1] == g else e.link_faces[1]
                if h not in seen and h[col] == f[col] and h.normal.angle(f.normal, 9.9) < 0.0025:
                    seen.add(h); region.append(h); stack.append(h)
        if len(region) > 1: regions.append(region)
    for region in regions:
        inside = set(region)
        edges = uniq(e for g in region for e in g.edges)
        border = [e for e in edges if sum(1 for g in e.link_faces if g in inside) == 1]
        verts = uniq(v for g in region for v in g.verts)
        inner = [e for e in edges if e not in border]
        # a simply connected polygon has Euler characteristic 1
        if len(verts) - len(edges) + len(region) != 1: continue
        bmesh.ops.dissolve_faces(bm, faces=region, use_verts=False)
    bm.normal_update()

def solve_corner(planes, mid):
    """point closest to all planes, pulled very weakly towards mid (so under-determined directions stay put)"""
    w = 1e-7
    M = Matrix(((w, 0, 0), (0, w, 0), (0, 0, w))); r = mid * w
    for n, d in planes:
        M += Matrix(((n.x * n.x, n.x * n.y, n.x * n.z), (n.y * n.x, n.y * n.y, n.y * n.z), (n.z * n.x, n.z * n.y, n.z * n.z)))
        r += n * d
    try: return M.inverted() @ r
    except ValueError: return None

def link_ok(e):
    """edge collapse keeps a closed manifold only if the end points share exactly the apexes of the edge's triangles"""
    a, b = e.verts
    na = {x.other_vert(a) for x in a.link_edges}; nb = {x.other_vert(b) for x in b.link_edges}
    common = na & nb
    apex = set()
    for f in e.link_faces:
        if len(f.verts) == 3: apex |= {v for v in f.verts if v not in (a, b)}
    return common == apex

def try_collapse(bm, e, others):
    a, b = e.verts; L = e.calc_length(); mid = (a.co + b.co) / 2
    faces = uniq(list(a.link_faces) + list(b.link_faces))
    big = [f for f in faces if width(f) > max(1.7 * L, 0.011) and planarity(f) < 0.0006]
    planes = []
    for f in big:
        n = f.normal.copy(); d = n.dot(f.calc_center_median())
        if not any(n.dot(m) > 0.9995 and abs(d - k) < 0.0004 for m, k in planes): planes.append((n, d))
    if len(planes) < 2: return False
    if any(n.dot(m) < -0.35 for i, (n, _) in enumerate(planes) for m, _ in planes[i + 1:]): return False    # opposite skins: a thin wall
    if others is not None:                                  # a joint line: another part continues a LARGE face next to the chamfer
        large = [(f.normal, f.normal.dot(f.calc_center_median())) for f in big if f.calc_area() > JOINT_AREA]
        if large:
            for co, nn, idx, dist in others[0].find_nearest_range(mid, 1.8 * L + 0.004):
                if others[1][idx] > JOINT_AREA and any(nn.dot(n) > 0.996 and abs(n.dot(co) - d) < 0.006 for n, d in large): return False
    p = solve_corner(planes, mid)
    if p is None or (p - mid).length > 1.15 * L + 0.001: return False
    if max(abs(n.dot(p) - d) for n, d in planes) > PLANE_TOL: return False
    # large faces that touch only one end must also contain the new point (already in planes); the shape must not fold
    if not link_ok(e): return False
    old = {f: f.normal.copy() for f in faces}
    pa, pb = a.co.copy(), b.co.copy()
    a.co = p; b.co = p
    folded = False
    for f in faces:
        if len([v for v in f.verts if v not in (a, b)]) + 1 < 3: continue      # this face disappears
        f.normal_update()
        if f.calc_area() > 4e-6 and old[f].dot(f.normal) < 0.35: folded = True; break
    a.co, b.co = pa, pb
    if folded:
        for f in faces: f.normal_update()
        return False
    bmesh.ops.pointmerge(bm, verts=[a, b], merge_co=p)
    return True

def dechamfer(bm, comp, others):
    changed = True; n = 0
    while changed:
        changed = False
        bm.edges.ensure_lookup_table()
        es = sorted(uniq(e for v in comp if v.is_valid for e in v.link_edges if e.calc_length() <= EDGE_MAX),
                    key=lambda e: (round(e.calc_length(), 5), sorted(tuple(round(x, 5) for x in v.co) for v in e.verts)))
        for e in es:
            if not e.is_valid or len(e.link_faces) != 2: continue
            for f in uniq(list(e.verts[0].link_faces) + list(e.verts[1].link_faces)): f.normal_update()
            if try_collapse(bm, e, others): n += 1; changed = True
        comp = [v for v in comp if v.is_valid]
    return n

def remove_rings(bm, comp, col, tol):
    """loft grids: remove a closed edge loop when both neighbouring quads of every column are nearly flat and same colour"""
    removed = 0; again = True; absorbed = {}                      # side edge (its two end points) -> original points on it
    while again:
        again = False
        done = set()
        for e in [e for v in comp if v.is_valid for e in v.link_edges]:
            if not e.is_valid or e in done: continue
            loop = walk_loop(e)
            if loop is None: done.add(e); continue
            done |= set(loop)
            merged = ring_removable(loop, col, tol, absorbed)
            if merged is None: continue
            verts = uniq(v for x in loop for v in x.verts)
            bmesh.ops.dissolve_edges(bm, edges=list(loop), use_verts=False, use_face_split=False)
            two = [v for v in verts if v.is_valid and len(v.link_edges) == 2]
            if two: bmesh.ops.dissolve_verts(bm, verts=two)
            absorbed.update(merged); bm.normal_update(); removed += 1; again = True
            break
        comp = [v for v in comp if v.is_valid]
    return removed

def walk_loop(e):
    """edge loop through 4-valent vertices between quads; None if it is not a clean closed ring"""
    if len(e.link_faces) != 2 or any(len(f.verts) != 4 for f in e.link_faces): return None
    loop = [e]; start, v = e.verts
    cur = e
    for _ in range(200):
        if v == start: return loop if len(loop) >= 5 else None
        if len(v.link_edges) != 4: return None
        fs = set(cur.link_faces)
        nxt = [x for x in v.link_edges if x != cur and not (set(x.link_faces) & fs)]
        if len(nxt) != 1 or len(nxt[0].link_faces) != 2 or any(len(f.verts) != 4 for f in nxt[0].link_faces): return None
        cur = nxt[0]; loop.append(cur); v = cur.other_vert(v)
    return None

def key(p, q):
    return frozenset((tuple(round(x, 5) for x in p), tuple(round(x, 5) for x in q)))

def ring_removable(loop, col, tol, absorbed):
    """None, or {new side edge: original points it replaces} when every removed point stays within tol of the new edge"""
    verts = uniq(v for e in loop for v in e.verts)
    for e in loop:
        a, b = e.link_faces
        if a[col] != b[col]: return None
        if a.normal.angle(b.normal, 9.9) > math.radians(32): return None
    merged = {}
    for v in verts:
        side = [x for x in v.link_edges if x not in loop]
        if len(side) != 2: return None
        p, q = side[0].other_vert(v), side[1].other_vert(v)
        if p in verts or q in verts: return None
        d = q.co - p.co
        if d.length < 1e-6: return None
        points = [v.co.copy()] + absorbed.get(key(p.co, v.co), []) + absorbed.get(key(v.co, q.co), [])
        for x in points:
            t = max(0.0, min(1.0, (x - p.co).dot(d) / d.length_squared))
            if (x - (p.co + d * t)).length > tol: return None
        merged[key(p.co, q.co)] = points
    return merged

def bolt_proxy(bm, comp, col):
    """round bolt head -> plain hexagonal prism (20 tris) without the head chamfer. Square caps and blocks are left alone."""
    faces = uniq(f for v in comp for f in v.link_faces)
    colour = max({f[col] for f in faces}, key=lambda c: sum(f.calc_area() for f in faces if f[col] == c))
    if len({f[col] for f in faces}) > 3: return False
    pts = [v.co.copy() for v in comp]
    c = sum(pts, Vector()) / len(pts)
    extent = lambda d: max(p.dot(d) for p in pts) - min(p.dot(d) for p in pts)
    normals = sorted({tuple(round(x, 3) for x in f.normal) for f in faces})
    axis = min((Vector(n).normalized() for n in normals), key=extent)          # the head axis is the thinnest face normal
    sides = {}
    for f in faces:
        if abs(f.normal.dot(axis)) < 0.35:
            k = tuple(round(x, 1) for x in f.normal); sides[k] = sides.get(k, 0.0) + f.calc_area()
    if not sides or sum(1 for a in sides.values() if a > 0.45 * max(sides.values())) < 6: return False
    u = axis.orthogonal().normalized(); w = axis.cross(u)
    base = min(p.dot(axis) for p in pts); tip = max(p.dot(axis) for p in pts)
    flat = [((p - c).dot(u), (p - c).dot(w)) for p in pts]
    far = max(flat, key=lambda q: q[0] * q[0] + q[1] * q[1]); a0 = math.atan2(far[1], far[0]); r = math.hypot(*far)
    ring = [u * (r * math.cos(a0 + i * math.pi / 3)) + w * (r * math.sin(a0 + i * math.pi / 3)) for i in range(6)]
    bmesh.ops.delete(bm, geom=comp, context='VERTS')
    lo = [bm.verts.new(c + q + axis * (base - c.dot(axis))) for q in ring]
    hi = [bm.verts.new(c + q * 0.86 + axis * (tip - c.dot(axis))) for q in ring]
    made = [bm.faces.new((lo[i], lo[(i + 1) % 6], hi[(i + 1) % 6], hi[i])) for i in range(6)]
    made += [bm.faces.new(hi), bm.faces.new(list(reversed(lo)))]
    for f in made: f[col] = colour
    return True

def hoop_section(bm, comp, col):
    """a flat band ring with a rectangular section -> triangular section: the hidden inner wall becomes one edge loop"""
    faces = uniq(f for v in comp for f in v.link_faces); n = len(comp) // 4
    if len(comp) % 4 or n < 8 or len(faces) != len(comp) or any(len(f.verts) != 4 for f in faces): return False
    c = sum((v.co for v in comp), Vector()) / len(comp)
    axis = min((Vector(d) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))), key=lambda d: max(v.co.dot(d) for v in comp) - min(v.co.dot(d) for v in comp))
    rad = {v: ((v.co - c) - axis * (v.co - c).dot(axis)).length for v in comp}
    order = sorted(comp, key=lambda v: rad[v]); inner = dict.fromkeys(order[:2 * n])
    if max(rad[v] for v in inner) > min(rad[v] for v in comp if v not in inner) - 0.004: return False
    thick = sum(rad[v] for v in comp if v not in inner) / (2 * n) - sum(rad[v] for v in inner) / (2 * n)
    height = max(v.co.dot(axis) for v in comp) - min(v.co.dot(axis) for v in comp)
    if not thick < 0.75 * height: return False                                  # rims and rails keep their section
    pairs = [tuple(e.verts) for e in uniq(e for v in inner for e in v.link_edges)
             if e.other_vert(e.verts[0]) in inner and e.verts[0] in inner and abs((e.verts[0].co - e.verts[1].co).dot(axis)) > 0.6 * height]
    if len(pairs) != n or len(uniq(v for p in pairs for v in p)) != 2 * n: return False
    for a, b in pairs: bmesh.ops.pointmerge(bm, verts=[a, b], merge_co=(a.co + b.co) / 2)
    return True

def simplify(mesh, stats=None, keep_joints=True, context=()):
    """mesh (flat palette: one UV per face) -> new mesh, colours kept per face.
    context: [(verts, polys)] of the other parts of the station, in this mesh's local space (joints across parts)"""
    bm = bmesh.new(); bm.from_mesh(mesh)
    uvl = bm.loops.layers.uv.active
    col = bm.faces.layers.int.new('cell'); table = []
    for f in bm.faces:
        uv = (round(f.loops[0][uvl].uv.x, 4), round(f.loops[0][uvl].uv.y, 4))
        if uv not in table: table.append(uv)
        f[col] = table.index(uv)
    bm.normal_update()
    merge_coplanar(bm, col)
    count = dict(chamfer=0, ring=0, tiny=0, hoop=0)
    comps = islands(bm); bm.verts.index_update()
    allpos = [v.co.copy() for v in bm.verts]
    polys = [[[v.index for v in f.verts] for f in uniq(f for v in comp for f in v.link_faces)] for comp in comps]
    boxes = [([min(v.co[i] for v in comp) for i in range(3)], [max(v.co[i] for v in comp) for i in range(3)]) for comp in comps]
    for ci, comp in enumerate(comps):
        lo, hi = boxes[ci]
        size = max(hi[i] - lo[i] for i in range(3)); diag = math.sqrt(sum((hi[i] - lo[i]) ** 2 for i in range(3)))
        others = None
        if keep_joints:
            near = [p for cj in range(len(comps)) if cj != ci and all(boxes[cj][0][i] < hi[i] + 0.05 and boxes[cj][1][i] > lo[i] - 0.05 for i in range(3))
                    for p in polys[cj]]
            pos = list(allpos)
            for verts, faces_ in context:
                off = len(pos); pos += verts
                near += [[off + i for i in p] for p in faces_
                         if all(min(verts[i][a] for i in p) < hi[a] + 0.05 and max(verts[i][a] for i in p) > lo[a] - 0.05 for a in range(3))]
            if near and size > SMALL: others = (BVHTree.FromPolygons(pos, near), [area(pos, p) for p in near])
        if size > 0.30 and hoop_section(bm, comp, col): count['hoop'] += 1; continue          # barrel hoops only
        count['chamfer'] += dechamfer(bm, comp, others)
        comp = [v for v in comp if v.is_valid]
        if size <= SMALL and sum(len(f.verts) - 2 for f in {f for v in comp for f in v.link_faces}) > 20:
            if bolt_proxy(bm, comp, col): count['tiny'] += 1; continue
        cross = sorted(hi[i] - lo[i] for i in range(3))[1]            # slender parts (handles) keep the tight tolerance
        count['ring'] += remove_rings(bm, comp, col, max(RING_TOL, min(RING_CAP, RING_REL * cross)))
    bm.normal_update()
    bad = [f for f in bm.faces if f.calc_area() < 1e-9]
    if bad: bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=uniq(e for f in bad for e in f.edges))
    merge_coplanar(bm, col)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.normal_update()
    for f in bm.faces:
        f.smooth = False
        for lp in f.loops: lp[uvl].uv = table[f[col]]
    bm.faces.layers.int.remove(col)
    out = mesh.copy(); bm.to_mesh(out); bm.free()
    if stats is not None:
        for k, v in count.items(): stats[k] = stats.get(k, 0) + v
    return out

def area(pos, poly):
    n = Vector()
    for i in range(1, len(poly) - 1): n += (pos[poly[i]] - pos[poly[0]]).cross(pos[poly[i + 1]] - pos[poly[0]])
    return n.length / 2

def health(mesh):
    bm = bmesh.new(); bm.from_mesh(mesh)
    r = (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for v in bm.verts if not v.link_faces),
         sum(1 for f in bm.faces if f.calc_area() < 1e-10), len(bm.faces))
    bm.free(); return r

def deviation(lod0, lod1):
    """largest distance of a LOD1 vertex from the LOD0 surface and of a LOD0 vertex from the LOD1 surface (m)"""
    def tree(m):
        m.calc_loop_triangles()
        return BVHTree.FromPolygons([v.co for v in m.vertices], [list(t.vertices) for t in m.loop_triangles])
    a, b = tree(lod0), tree(lod1)
    return (max(a.find_nearest(v.co)[3] for v in lod1.vertices), max(b.find_nearest(v.co)[3] for v in lod0.vertices))
