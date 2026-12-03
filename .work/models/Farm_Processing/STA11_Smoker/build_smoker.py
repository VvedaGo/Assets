# STA-11 Smoking cabinet -> FMS_Workshop_STA_11. Fix 2026-12-03: door hardware on the outer face, door closes in front of the
# frame on a real hinge axis, racks clear the posts; authored LOD1.
# Headless: blender --background --factory-startup --python build_smoker.py [-- check]
#   no args  : LOD0 + LOD1 build, checks, motion checks, FBX + .fbm + library .blend + preview, swapped into art/ atomically
#   -- check : build + checks + draft render to %TEMP% only
# Do NOT run Tools/blender/make_lod1.py on this asset (the LOD1 is authored here).
import bpy, bmesh, math, os, sys, tempfile
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True                 # no __pycache__ in _common / Tools
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_common'))
import station_kit as kit
import station_render
from station_kit import Part, sweep, ngon, rect_prism, chamf_rect, slab, lbeam
import pack_shapes as ps

NAME = 'FMS_Workshop_STA_11'
st = kit.Station(NAME, 'STA11', ('#A7A39A', '#D0583F', '#DCC9A0'), Path(__file__).resolve().parent)   # same 16 colours as before
WOOD, DARK, MID, CREAM, CD, RED, RD, METAL, MD, ML, _C10, SOOT, _C12, STONE, BRICK, MORTAR = range(16)

# ---------------- door and rack dimensions (m), front = -Y ----------------
DOOR_HW = 0.330                      # door half width
DOOR_YB, DOOR_YF = -0.340, -0.390    # inner (back) and outer (front) face of the closed door; the frame ends at y -0.336
DOOR_Z0, DOOR_Z1 = 0.522, 1.192
HINGE = Vector((-DOOR_HW, -0.408, 0.50))            # vertical axis in front of the outer face, at the left edge
OPEN = 100.0                         # the door is stored open by this angle (as before)
HINGE_Z = (0.665, 1.060)
HANDLE_X = 0.287
RACK_HW = 0.258                      # rack half width; the posts leave |x| < 0.270
RACK_Z = (0.72, 0.98)
SLIDE = 0.22
roof = lambda x: 1.535 - abs(x) * 0.622

# ---------------- local helpers (same shapes as the approved first build) ----------------
def block(P, n, poly, y0, y1, col, bevel=0):
    cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
    front = [(x + (bevel if x < cx else -bevel), y0, z + (bevel if z < cz else -bevel)) for x, z in poly]
    P.loft(n, [front, [(x, y1, z) for x, z in poly]], col, col, col)

def box(P, n, x, y, z, w, d, h, col, ch=0.004):
    if ch and n in ('post', 'cap', 'slab', 'rail', 'door_stile', 'door_rail', 'ridge', 'arch_jamb'):
        rect_prism(P, n, x, y, w, d, min(ch, w / 8, d / 8), [(z, 0), (z + h, 0)], col, col, col, ground=z == 0)
    else:
        block(P, n, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)], y - d / 2, y + d / 2, col,
              bevel=0.004 if n == 'brick' else 0)

def beam(P, n, a, b, w, d, col):
    sweep(P, n, a, b, chamf_rect(w, d, 0.005), [(0, 1, 0), (1, 1, 0)], col, col, col, ref=(0, 1, 0))

def cyl(P, n, a, b, r, col, N=8):
    sweep(P, n, a, b, ngon(r, N, math.pi / N), [(0, 1, 0), (1, 1, 0)], col, col, col,
          ref=(1, 0, 0) if abs(Vector(b).z - Vector(a).z) > 0.001 else (0, 0, 1))

def brick_layout():
    """(axis, side, centre along the face, z, length): running bond, three courses"""
    for j in range(3):
        z = 0.008 + j * 0.133
        edges = [-0.402, -0.268, 0.0, 0.268, 0.402] if j % 2 else [-0.402, -0.134, 0.134, 0.402]
        for s in (-1, 1):
            for a, b in zip(edges, edges[1:]): yield 'y', s, (a + b) / 2, z, b - a - 0.012
        edges = [-0.342, -0.228, 0, 0.228, 0.342] if j % 2 else [-0.342, -0.114, 0.114, 0.342]
        for s in (-1, 1):
            for a, b in zip(edges, edges[1:]): yield 'x', s, (a + b) / 2, z, b - a - 0.012

def flue_cap(P):
    x, y = 0.195, 0.09
    P.loft('flue_cap', [[Vector((x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4), z)) for k in range(8)]
                        for r, z in ((0.105, 1.72), (0.105, 1.738), (0.025, 1.80))], METAL, MD, ML)

def hinge_mounts(P, n):
    """fixed half of the two hinges: a leaf on the front of the left post carrying a knuckle on the door axis"""
    for zc in HINGE_Z:
        slab(P, 'door_bracket', HINGE.x - 0.042, HINGE.x - 0.003, HINGE.y - 0.008, -0.318, zc - 0.069, zc - 0.0355, METAL, ML)
        cyl(P, 'door_knuckle', (HINGE.x, HINGE.y, zc - 0.0695), (HINGE.x, HINGE.y, zc - 0.035), 0.016, ML, n)

# ================================ LOD0 ================================
def body():
    P = Part('Body')
    box(P, 'mortar', 0, 0, 0, 0.804, 0.684, 0.405, MORTAR, 0)
    for axis, s, c, z, length in brick_layout():
        if axis == 'y': box(P, 'brick', c, s * 0.351, z, length, 0.032, 0.121, BRICK, 0)
        else: box(P, 'brick', s * 0.411, c, z, 0.032, length, 0.1202, BRICK, 0)
    for y in (-0.328, 0.328):
        for x in (-0.28, 0, 0.28): box(P, 'slab', x, y, 0.405, 0.28, 0.104, 0.075, STONE, 0.012)
    for x in (-0.368, 0.368): box(P, 'slab', x, 0, 0.405, 0.104, 0.552, 0.075, STONE, 0.012)
    box(P, 'floor', 0, 0, 0.465, 0.66, 0.58, 0.045, DARK)
    poly = [(-0.145, 0.012), (0.145, 0.012), (0.145, 0.17)] + [(0.145 * math.cos(a), 0.17 + 0.145 * math.sin(a)) for a in [k * math.pi / 8 for k in range(1, 9)]]
    block(P, 'firebox', poly, -0.389, -0.3605, MD)
    for s in (-1, 1): box(P, 'arch_jamb', s * 0.18, -0.381, 0.005, 0.068, 0.064, 0.165, STONE)
    for j in range(5):
        a = j * math.pi / 5 + 0.022; b = (j + 1) * math.pi / 5 - 0.022; ro = 0.225 if j == 2 else 0.215
        poly = [(0.15 * math.cos(a), 0.17 + 0.15 * math.sin(a)), (ro * math.cos(a), 0.17 + ro * math.sin(a)),
                (ro * math.cos(b), 0.17 + ro * math.sin(b)), (0.15 * math.cos(b), 0.17 + 0.15 * math.sin(b))]
        block(P, 'arch', poly, -0.416, -0.36, STONE)
    box(P, 'fire_handle', 0, -0.404, 0.115, 0.115, 0.034, 0.035, METAL)
    for z in (0.06, 0.185): box(P, 'fire_hinge', 0.122, -0.405, z, 0.049, 0.035, 0.036, METAL)
    for x in (-0.315, 0.315):
        for y in (-0.275, 0.275):
            box(P, 'post', x, y, 0.48, 0.09, 0.09, 0.80, WOOD, 0.008)
            for z in (0.4795, 1.1995): box(P, 'cap', x, y - 0.008, z, 0.104, 0.107, 0.081, RED, 0.008)
    for y in (-0.275, 0.275):
        for z in (0.4805, 1.2005): box(P, 'rail', 0, y, z, 0.64, 0.088, 0.079, DARK, 0.008)
    box(P, 'back_core', 0, 0.282, 0.54, 0.55, 0.020, 0.68, SOOT, 0)
    for i in range(6): box(P, 'back_board', -0.27 + (i + 0.5) * 0.09, 0.285, 0.53, 0.086, 0.045, 0.6892, DARK, 0.003)
    for s in (-1, 1):
        box(P, 'side_core', s * 0.329, 0, 0.54, 0.026, 0.55, 0.68, SOOT, 0)
        for j in range(6): box(P, 'side_board', s * 0.326, -0.27 + (j + 0.5) * 0.09, 0.53, 0.045, 0.086, 0.6892, DARK, 0.003)
        for z in (0.695, 0.955): box(P, 'cleat', s * 0.266, 0, z, 0.070, 0.55, 0.025, WOOD)      # wider, inward: carries the narrower rack
    for y in (-0.279, 0.279):
        for j in range(5):
            a = -0.315 + j * 0.126 + 0.002; b = a + 0.122
            block(P, 'gable', [(a, 1.275), (b, 1.275), (b, roof(b)), (a, roof(a))], y - 0.022, y + 0.022, CREAM)
        box(P, 'gable_peg', 0, y - 0.025 if y < 0 else y + 0.025, 1.365, 0.084, 0.055, 0.105, RED, 0.006)
    for s in (-1, 1):
        for j in range(4):
            a = Vector((0, -0.3 + j * 0.2, roof(0))); b = Vector((s * 0.435, -0.3 + j * 0.2, roof(0.435)))
            beam(P, 'roof', a, b, 0.197, 0.068, WOOD)
    box(P, 'ridge', 0, 0, 1.52, 0.10, 0.81, 0.065, DARK, 0.008)
    x, y = 0.195, 0.09
    cyl(P, 'collar', (x, y, 1.395), (x, y, 1.51), 0.095, METAL)
    cyl(P, 'flue', (x, y, 1.48), (x, y, 1.735), 0.066, METAL)
    for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        a = Vector((x + dx * 0.081, y + dy * 0.081, 1.458))
        cyl(P, 'collar_bolt', a, a + Vector((dx * 0.028, dy * 0.028, 0)), 0.023, ML, 6)
    flue_cap(P)
    hinge_mounts(P, 6)
    return P

def door_frame(P, stile, rail):
    """stiles, rails, plank panel and the two inner ledges of the closed door"""
    yc = (DOOR_YB + DOOR_YF) / 2; d = DOOR_YB - DOOR_YF
    for sx in (-1, 1): stile(P, sx * (DOOR_HW - 0.037), yc, d)
    for z in (DOOR_Z0 + 0.002, DOOR_Z1 - 0.077): rail(P, z, yc, d - 0.004)       # 2 mm inside the stile faces: no coplanar skins
    for j in range(5): box(P, 'door_plank', -0.256 + (j + 0.5) * 0.1024, -0.362, 0.58, 0.095, 0.032, 0.55, CREAM, 0.003)
    for z in (0.680, 0.985): slab(P, 'door_ledge', -0.200, 0.200, -0.350, -0.333, z, z + 0.045, WOOD)

def door_hardware(P, knuckle_n, bolts):
    for zc in HINGE_Z:                                                           # strap hinges on the OUTER face
        slab(P, 'hinge_plate', HINGE.x + 0.002, HINGE.x + 0.150, DOOR_YF - 0.012, DOOR_YF + 0.013, zc - 0.033, zc + 0.033, METAL, ML)
        cyl(P, 'hinge_barrel', (HINGE.x, HINGE.y, zc - 0.034), (HINGE.x, HINGE.y, zc + 0.042), 0.016, ML, knuckle_n)
        slab(P, 'hinge_back', HINGE.x + 0.062, HINGE.x + 0.140, DOOR_YB - 0.002, -0.329, zc - 0.022, zc + 0.022, METAL, ML)   # through-bolt plate inside
        if bolts:
            for x in (HINGE.x + 0.052, HINGE.x + 0.114):
                cyl(P, 'hinge_bolt', (x, DOOR_YF - 0.010, zc), (x, DOOR_YF - 0.027, zc), 0.013, ML, 6)
    for z in (0.759, 0.961):                                                     # D handle on the OUTER face
        slab(P, 'handle_foot', HANDLE_X - 0.028, HANDLE_X + 0.028, DOOR_YF - 0.018, DOOR_YF + 0.002, z, z + 0.045, METAL, ML)
    path = [(-0.400, 0.781), (-0.452, 0.806), (-0.452, 0.959), (-0.400, 0.984)]
    ps.path_sweep(P, 'handle', [Vector((HANDLE_X, y, z)) for y, z in path], (1, 0, 0),
                  [(-0.016, -0.016), (0.016, -0.016), (0.016, 0.016), (-0.016, 0.016)], METAL, METAL)

def bake_open(P):
    """store the door open: same hinge, root-aligned axes (identity rotation on the exported node)"""
    M = Matrix.Translation(HINGE) @ Matrix.Rotation(math.radians(-OPEN), 4, 'Z') @ Matrix.Translation(-HINGE)
    for v in P.bm.verts: v.co = M @ v.co
    return P

def door():
    P = Part('Door')
    door_frame(P, lambda P, x, yc, d: box(P, 'door_stile', x, yc, DOOR_Z0, 0.074, d, DOOR_Z1 - DOOR_Z0, DARK, 0.009),
               lambda P, z, yc, d: box(P, 'door_rail', 0, yc, z, 2 * (DOOR_HW - 0.070), d, 0.075, DARK, 0.009))
    door_hardware(P, 6, True)
    return bake_open(P)

def rack(i):
    P = Part('Rack_' + str(i)); z = RACK_Z[i - 1]
    for x in (-(RACK_HW - 0.021), RACK_HW - 0.021): box(P, 'rack_side', x, 0, z, 0.042, 0.52, 0.035, CD, 0.003)
    for y in (-0.2385, 0.2385): box(P, 'rack_rail', 0, y, z + 0.001, 2 * RACK_HW - 0.002, 0.042, 0.033, CD, 0.003)
    for j in range(7): box(P, 'slat', -0.210 + (j + 0.5) * 0.420 / 7, 0, z + 0.017, 0.028, 0.46, 0.0175, CREAM, 0.003)
    return P

# ================================ authored LOD1 (same parts and pivots) ================================
# Bricks become 6-tri pyramids whose apex is buried in the mortar core; boards, slabs and gable planks are merged; bolts dropped.
def lod_body():
    P = Part('Body')
    box(P, 'mortar', 0, 0, 0, 0.804, 0.684, 0.405, MORTAR, 0)
    for axis, s, c, z, length in brick_layout():
        l, h = length / 2, 0.1210 / 2; zc = z + h; deep = 0.22
        if axis == 'y':
            face = [Vector((c + q * l, s * 0.367, zc + r * h)) for q, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            apex = Vector((c, s * (0.367 - deep), zc))
        else:
            face = [Vector((s * 0.427, c + q * l, zc + r * (h - 0.0004))) for q, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            apex = Vector((s * (0.427 - deep), c, zc))
        vs = [P.bm.verts.new(v) for v in face]; tip = P.bm.verts.new(apex)
        fs = [P.face(vs, BRICK)] + [P.face([vs[(i + 1) % 4], vs[i], tip], BRICK) for i in range(4)]
        P.comp.append(('brick', fs, False))
    for y in (-0.328, 0.328): slab(P, 'slab', -0.42, 0.42, y - 0.052, y + 0.052, 0.405, 0.480, STONE)
    for x in (-0.368, 0.368): slab(P, 'slab', x - 0.052, x + 0.052, -0.276, 0.276, 0.405, 0.4795, STONE)
    box(P, 'floor', 0, 0, 0.465, 0.66, 0.58, 0.045, DARK)
    poly = [(-0.145, 0.012), (0.145, 0.012), (0.145, 0.17)] + [(0.145 * math.cos(a), 0.17 + 0.145 * math.sin(a)) for a in [k * math.pi / 4 for k in range(1, 5)]]
    block(P, 'firebox', poly, -0.389, -0.3605, MD)
    for s in (-1, 1): slab(P, 'arch_jamb', s * 0.18 - 0.034, s * 0.18 + 0.034, -0.413, -0.349, 0.005, 0.170, STONE)
    for j in range(5):
        a = j * math.pi / 5 + 0.022; b = (j + 1) * math.pi / 5 - 0.022; ro = 0.225 if j == 2 else 0.215
        poly = [(0.15 * math.cos(a), 0.17 + 0.15 * math.sin(a)), (ro * math.cos(a), 0.17 + ro * math.sin(a)),
                (ro * math.cos(b), 0.17 + ro * math.sin(b)), (0.15 * math.cos(b), 0.17 + 0.15 * math.sin(b))]
        block(P, 'arch', poly, -0.416, -0.36, STONE)
    box(P, 'fire_handle', 0, -0.404, 0.115, 0.115, 0.034, 0.035, METAL)
    for z in (0.06, 0.185): box(P, 'fire_hinge', 0.122, -0.405, z, 0.049, 0.035, 0.036, METAL)
    for x in (-0.315, 0.315):
        for y in (-0.275, 0.275):
            slab(P, 'post', x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.48, 1.28, WOOD)
            for z in (0.4795, 1.1995): slab(P, 'cap', x - 0.052, x + 0.052, y - 0.0615, y + 0.0455, z, z + 0.081, RED)
    for y in (-0.275, 0.275):
        for z in (0.48, 1.20): slab(P, 'rail', -0.32, 0.32, y - 0.044, y + 0.044, z + 0.0005, z + 0.0795, DARK)
    box(P, 'back_core', 0, 0.282, 0.54, 0.55, 0.020, 0.68, SOOT, 0)
    for i in range(3): box(P, 'back_board', -0.27 + (i + 0.5) * 0.18, 0.285, 0.53, 0.176, 0.045, 0.6892, DARK, 0.003)
    for s in (-1, 1):
        box(P, 'side_core', s * 0.329, 0, 0.54, 0.026, 0.55, 0.68, SOOT, 0)
        for j in range(3): box(P, 'side_board', s * 0.326, -0.27 + (j + 0.5) * 0.18, 0.53, 0.045, 0.176, 0.6892, DARK, 0.003)
        for z in (0.695, 0.955): box(P, 'cleat', s * 0.266, 0, z, 0.070, 0.55, 0.025, WOOD)
    for y in (-0.279, 0.279):
        block(P, 'gable', [(-0.313, 1.275), (0.313, 1.275), (0.313, roof(0.313)), (0, roof(0)), (-0.313, roof(0.313))], y - 0.022, y + 0.022, CREAM)
        box(P, 'gable_peg', 0, y - 0.025 if y < 0 else y + 0.025, 1.365, 0.084, 0.055, 0.105, RED, 0.006)
    for s in (-1, 1):
        for j in range(4):
            lbeam(P, 'roof', (0, -0.3 + j * 0.2, roof(0)), (s * 0.435, -0.3 + j * 0.2, roof(0.435)), 0.068, 0.197, WOOD, ref=(0, 1, 0))
    slab(P, 'ridge', -0.05, 0.05, -0.405, 0.405, 1.52, 1.585, DARK)
    x, y = 0.195, 0.09
    cyl(P, 'collar', (x, y, 1.395), (x, y, 1.51), 0.095, METAL)
    cyl(P, 'flue', (x, y, 1.48), (x, y, 1.735), 0.066, METAL)
    for dx, dy in ((0, -1), (1, 0)):
        slab(P, 'collar_bolt', x + dx * 0.095 - 0.018, x + dx * 0.095 + 0.018, y + dy * 0.095 - 0.018, y + dy * 0.095 + 0.018, 1.440, 1.476, ML)
    flue_cap(P)
    hinge_mounts(P, 6)
    return P

def lod_door():
    P = Part('Door')
    door_frame(P, lambda P, x, yc, d: slab(P, 'door_stile', x - 0.037, x + 0.037, yc - d / 2, yc + d / 2, DOOR_Z0, DOOR_Z1, DARK),
               lambda P, z, yc, d: slab(P, 'door_rail', -(DOOR_HW - 0.070), DOOR_HW - 0.070, yc - d / 2, yc + d / 2, z, z + 0.075, DARK))
    door_hardware(P, 6, False)
    return bake_open(P)

def lod_rack(i):
    return rack(i)                                          # already plain 12-tri boxes; shared so the silhouette cannot drift

# ================================ build and checks ================================
st.add(body())
st.add(door(), HINGE)
st.add(rack(1), (0, 0, RACK_Z[0]))
st.add(rack(2), (0, 0, RACK_Z[1]))
for _P in (lod_body(), lod_door(), lod_rack(1), lod_rack(2)): st.add_lod1(_P)
st.build((1600, 3000))
st.connectivity()

def zfight(o, eps=1e-4):
    """visible z-fighting candidates: coplanar overlapping faces that look the SAME way (back-to-back contacts are hidden)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm); bad = set()
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal
        for co, nn, idx, d in tree.find_nearest_range(c, 0.002):
            if idx is None or idx == f.index: continue
            g = bm.faces[idx]
            if g.normal.dot(n) > 1 - 1e-4 and abs((g.calc_center_median() - c).dot(n)) < eps and not {v.index for v in g.verts} & {v.index for v in f.verts}:
                bad.add(tuple(sorted((f.index, idx))))
    out = [(st._comp_at(o, bm.faces[i].calc_center_median() + o.matrix_world.translation),
            st._comp_at(o, bm.faces[j].calc_center_median() + o.matrix_world.translation),
            [round(x, 3) for x in bm.faces[i].calc_center_median() + o.matrix_world.translation]) for i, j in sorted(bad)]
    bm.free(); return out

for o in list(st.obs.values()) + list(st.obs1.values()):
    found = zfight(o)
    agg = {}
    for a, b, c in found: agg.setdefault((a.split('#')[0], b.split('#')[0]), []).append(c)
    print(f'  {o.name}: same-facing coplanar overlaps {len(found)} ' + str([(k, len(v), v[0]) for k, v in agg.items()][:8]))
    if found: st.errors.append(('z-fighting', o.name, len(found)))

def door_pose(theta):
    """theta = opening angle from closed; the stored pose is theta = OPEN"""
    return Matrix.Translation(HINGE) @ Matrix.Rotation(math.radians(OPEN - theta), 4, 'Z') @ Matrix.Translation(-HINGE)

def slide(s): return Matrix.Translation((0, -s, 0))

contact = {('Rack_1.rack_side', 'Body.cleat'), ('Rack_2.rack_side', 'Body.cleat')}       # racks rest on the cleats
swing = [0, 2, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100, 105, 110]
st.motion('door swing', [(f'theta {t}', {'Door': door_pose(t)}) for t in swing], contact)
st.motion('racks, door as stored', [(f'slide {s:.3f} {who}', {k: slide(s) for k in who}) for s in (0, 0.055, 0.11, 0.165, SLIDE)
                                    for who in (('Rack_1',), ('Rack_2',), ('Rack_1', 'Rack_2'))], contact)

def clean(theta):
    """both racks fully out with the door at theta: does anything intersect?"""
    keep = list(st.errors)
    st._motion(f'probe theta {theta}', st.comps, [('full', {'Door': door_pose(theta), 'Rack_1': slide(SLIDE), 'Rack_2': slide(SLIDE)})], contact)
    ok = len(st.errors) == len(keep); st.errors[:] = keep; return ok

probe = {t: clean(t) for t in (60, 70, 80, 85, 88, 90, 92, 95, 100, 110)}
MIN_OPEN = min((t for t in probe if all(v for k, v in probe.items() if k >= t)), default=None)
print('RACKS fully out are clear for door angles', {k: v for k, v in probe.items()}, '-> minimum', MIN_OPEN)
st.motion('racks fully out, door sweeping above the minimum', [(f'theta {t}', {'Door': door_pose(t), 'Rack_1': slide(SLIDE), 'Rack_2': slide(SLIDE)})
                                                              for t in (MIN_OPEN, 95, 100, 105, 110)], contact)

def span(objs, T=None):
    pts = []
    for k, o in objs.items():
        M = (T or {}).get(k)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            pts.append(M @ p if M else p)
    return [(round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)) for i in range(3)]
print('BOUNDS stored pose', span(st.obs))
print('BOUNDS door closed', span(st.obs, {'Door': door_pose(0)}))
print('BOUNDS door stored, racks out', span(st.obs, {'Rack_1': slide(SLIDE), 'Rack_2': slide(SLIDE)}))

PREVIEW = dict(view=(0.48, -1.0, 0.40), fill_h=0.88, fill_w=0.78, sun_e=3.4)
if 'check' in sys.argv:
    out = os.path.join(tempfile.gettempdir(), 'FarmProcessing_check', 'STA11'); os.makedirs(out, exist_ok=True)
    print('ERRORS', st.errors)
    for o in st.obs1.values(): o.hide_render = True
    station_render.preview(list(st.obs.values()), os.path.join(out, 'draft.png'), **PREVIEW)
    print('draft', out)
else:
    st.finish(PREVIEW)
