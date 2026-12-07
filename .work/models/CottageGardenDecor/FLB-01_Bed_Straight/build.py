# build.py - FLB-01 Straight flower bed 2x1 (FMS_Garden_Bed_Straight + mesh variant _Planted), pack CottageGardenDecor
# (Cottage Garden Decor), atlas F Garden_Flora.
# Headless:
#   set PYTHONUTF8=1
#   blender.exe --background --factory-startup --python build.py -- FLB-01 build|views|export|verify
#   build  = build both models (base; _Planted LOD0 + authored LOD1 "<part>_Low1") + printed checks (topology, coplanar,
#            ground, tris, SNAP) + check renders to %TEMP%/assetnew_check/FLB-01/
#   views  = build + STORE-04 sheets (front/back/left/right/top/3-4) of base, _Planted, _Planted LOD1 and the
#            LOD0 | LOD1 close-up sheet (3/4 + front) to %TEMP%/assetnew_check/FLB-01/
#   export = build + 2 FBX (base; _Planted WITH its _Low1 parts; each with its .fbm) + 2 collection-only .blend + ONE
#            preview (base) + FBX re-import verify + geometry dump (JSON, SHA1 of all meshes incl. LOD1)
#   verify = only re-import both FBX in art/
#   LOD1 (only _Planted, catalogue) is authored here (STORE-05/06, PIPE-08): no make_lod1.py step (it would decimate).
# Live (MCP execute_blender_code):
#   p = r'<repo>\.work\models\CottageGardenDecor\FLB-01_Bed_Straight\build.py'
#   exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), {'__file__': p, 'LIVE_ARGS': ['FLB-01', 'build']})
#   Live mode touches only the collection FLB-01_Bed_Straight and its child FLB-01_Bed_Straight_Planted.
#   Headless the collections are named FMS_Garden_Bed_Straight / FMS_Garden_Bed_Straight_Planted.
# STORE rework 2026-12-04: backing ring under the kerb joints (no soil through the 0.01 reveals); _Planted re-planted
# as low edging rows + 3 tall lupin accents (STORE-01); LOD1 authored in this script.
# Axes (Blender): X = long side (2.0), Y = short side (1.0), Z = up. Pivot: centre of the footprint on the ground.
import bpy, bmesh, math, os, sys, json, hashlib, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

# ---------------- CONFIG ----------------
HERE = os.path.dirname(os.path.abspath(globals().get('__file__', '')))
REPO = os.environ.get('PACK_REPO') or os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
TOOLS = os.environ.get('PACK_TOOLS') or os.path.join(REPO, 'Tools', 'blender')
ART = os.environ.get('PACK_ART') or os.path.join(REPO, 'art', 'CottageGardenDecor')
CHECK_DIR = os.path.join(os.environ.get('TEMP', '.'), 'assetnew_check', 'FLB-01')
NAME = 'FMS_Garden_Bed_Straight'
VAR = '_Planted'
PREVIEW = 'FMS_Garden_FLB_01_Preview.png'
ATLAS_TEX = 'FMS_Garden_AtlasF.png'          # shared atlas F (Garden_Flora) - READ ONLY here
ATLAS_MAT = 'M_Garden_Flora'
BUDGET, BUDGET_VAR = 300, 1500
PAL_F = ['#6E9F4A', '#8AB257', '#4E7A3A', '#3F6B3A',
         '#C8473B', '#A8372E', '#E58FA0', '#F2B8C2',
         '#F4F1E8', '#A58BC9', '#3A3A3F', '#E8B83A',
         '#805433', '#7A5233', '#A7A39A', '#C9C3B6']
LEAF, LEAF_UP, LEAF_DN = 0, 1, 2
PINK, PINK_L, WHITE, LILAC, YELLOW = 6, 7, 8, 9, 11
SOIL, STEM, STONE, STONE_L = 12, 13, 14, 15
# ----------------------------------------
sys.dont_write_bytecode = True                # no __pycache__ inside Tools/ (read-only shared helpers)
sys.path.insert(0, TOOLS)
import pack_common as pc
from pack_common import Part

LIVE = 'LIVE_ARGS' in globals()
ARGS = globals().get('LIVE_ARGS') or (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
ID = ARGS[0] if ARGS else 'FLB-01'
MODE = ARGS[1] if len(ARGS) > 1 else 'build'
COLL = 'FLB-01_Bed_Straight' if LIVE else NAME
COLL_VAR = COLL + VAR
TAU = 2 * math.pi

# ============ snap contract (CATALOG «Модули и стыковка» 6, grid 1.0) ============
HX, HY = 1.0, 0.5                 # footprint half sizes (2.0 x 1.0)
BW, BH = 0.12, 0.25               # border width (inside the footprint), border top
JOINT = 0.01                      # reveal between blocks (spec: small 0.01 reveal allowed)
SOIL_CROWN, SOIL_RIM = 0.20, 0.16
SOIL_IN = 0.01                    # soil skirt reaches 0.01 into the blocks (closed against the inner faces, no coplanar faces)
SOIL_Z0 = 0.005                   # soil bottom (5 mm above the block bottoms: no coplanar bottom faces)
PLANT_MARGIN = 0.02               # plants at least 0.02 inside the outer faces
H_MAX, H_END = 0.70, 0.45         # planting crown on the centre line / at the short ends

# ============ border: 12 hewn blocks, staggered joints (lengths 0.33-0.56) ============
# long sides run the full 2.0 (corner blocks belong to them); short sides fill the inner 0.74 between them
LONG_S = [0.55, 0.45, 0.52, 0.45]          # front (-Y), from -X; sum + 3 joints = 2.0
LONG_N = [0.42, 0.56, 0.48, 0.51]          # back (+Y), from -X (joints staggered against the front)
SHORT_W = [0.40, 0.33]                     # -X end, from -Y; sum + 1 joint = 0.74 (inner span between the long blocks)
SHORT_E = [0.33, 0.40]                     # +X end, from -Y

# ============ soil mound (faceted, flat shaded) ============
# rim ring CCW (x, y, z) on the rectangle reaching SOIL_IN into the blocks; interior points (x, y, z), crown on the centre line
RX, RY = HX - BW + SOIL_IN, HY - BW + SOIL_IN        # 0.89, 0.39
SOIL_RIM_PTS = [(-RX, -RY, 0.146), (-0.50, -RY, 0.163), (-0.05, -RY, 0.150), (0.42, -RY, 0.164), (RX, -RY, 0.147),
                (RX, 0.02, 0.165), (RX, RY, 0.146), (0.60, RY, 0.162), (0.20, RY, 0.149), (-0.30, RY, 0.164),
                (-RX, RY, 0.147), (-RX, -0.02, 0.165)]
# crown line alternating 0.20 / 0.19 (cross ridges), side valleys 0.157-0.162 -> facets with readable light/dark planes.
# 8 interior points -> 26 top + 24 skirt + 10 bottom = 60 tris: at make_lod1's threshold (> 60 is decimated), so the
# soil keeps its exact LOD0 shape (rim closed against the blocks) in the _Planted LOD1.
SOIL_INNER_PTS = [(-0.60, 0.02, 0.192), (-0.24, -0.04, 0.200), (0.12, 0.04, 0.188), (0.50, -0.02, 0.200),
                  (-0.42, 0.22, 0.158), (0.30, 0.22, 0.157), (-0.06, -0.22, 0.162), (0.66, -0.20, 0.161)]

# ============ kerb joint backing (STORE rework: no soil through the 0.01 reveals) ============
# one closed ring prism inside the kerb band, z 0.002..0.245: hidden inside the blocks, visible only in the joints as a
# recessed grey line (as in the reference). Review R4 FIX 1: trapezoid section - the TOP edges lie exactly on the outer
# (inset 0) and inner (inset BW) kerb faces, so the top view of a joint is closed edge to edge (no background / soil
# pixel); the BOTTOM edges are 0.01 inside, so the side faces lean 2.4 deg and are never coplanar with a block face.
BACK_TOP = (0.0, BW)              # (outer, inner) inset at z BACK_Z1
BACK_BOT = (0.01, BW - 0.01)      # (outer, inner) inset at z BACK_Z0
BACK_Z0, BACK_Z1 = 0.002, 0.245

# ============ planting (_Planted), STORE rework 2026-12-04 (STORE-01) ============
# structure: two LOW EDGING ROWS of cushions along the long sides (top ~0.33) + 3 TALL LUPIN ACCENTS on the centre line
# (lilac spikes to 0.64 / 0.70 / 0.64) + 2 low centre cushions between them. Silhouette: flat low band + three spires.
ROW_Y = 0.245                                    # edging rows at y = -0.245 (front) / +0.245 (back)
ROW_X = [-0.72 + 0.24 * i for i in range(7)]     # 7 cushions per row, overlapping along X -> one continuous low band
ROW_JIT = [(0.012, 0.00), (-0.010, 0.02), (0.008, -0.01), (-0.012, 0.015), (0.010, -0.015), (-0.008, 0.01), (0.012, 0.0)]
CUSH_D, CUSH_DY, CUSH_H, CUSH_W = 0.31, 0.23, 0.62, 0.45   # cushion length X, width Y, height / length, widest ring
ROW_CUPS = {-1: (YELLOW, PINK), 1: (WHITE, PINK)}   # front row / back row: cup colour alternates per cushion
CUP_OFFS = ((-0.065, 0.03), (0.06, -0.025))      # 2 small cups per cushion (x, y*side), leaning outwards 25 deg
ACCENTS = [(-0.55, 0.64, 81), (0.0, 0.70, 82), (0.55, 0.64, 83)]   # x, tallest spike tip, seed (y = 0)
ACC_D, ACC_H = 0.28, 0.85
ACC_RING = 0.07                                  # 4 ring spikes at this offset, tips 0.06-0.10 below the centre spike
MIDS = [(-0.275, WHITE, 91), (0.275, YELLOW, 92)]   # low centre cushions between the accents (1 cup each)
DROP_SINK = 0.03                  # drop bottom below the soil surface
CUSH_SINK = 0.025


def pol(az, r, z=0.0):
    a = math.radians(az); return Vector((r * math.cos(a), r * math.sin(a), z))


# ============ helpers copied from PLT-01 build.py (approved generator) ============
def ring(O, a, r, n, a0, ref=(1, 0, 0)):
    a = Vector(a).normalized(); ref = Vector(ref)
    if abs(a.dot(ref.normalized())) > 0.9: ref = Vector((0, 1, 0))
    t, e1, e2 = pc.basis(a, ref)
    angs = [a0 + TAU * k / n for k in range(n)]
    return [O + e1 * (r * math.cos(g)) + e2 * (r * math.sin(g)) for g in angs], angs


def bridge(P, A, angA, B, angB, slot):
    """triangle strip between two closed rings of different vertex counts, zipped by angle (PLT-01)"""
    nA, nB = len(A), len(B); faces = []
    ua = [angA[0] + ((angA[i] - angA[0]) % TAU) for i in range(nA)] + [angA[0] + TAU]
    j0 = min(range(nB), key=lambda j: abs(((angB[j] - angA[0] + math.pi) % TAU) - math.pi))
    b0 = angA[0] + (((angB[j0] - angA[0] + math.pi) % TAU) - math.pi)
    ub = [b0 + ((angB[(j0 + k) % nB] - angB[j0]) % TAU) for k in range(nB)] + [b0 + TAU]
    i = j = 0
    while i < nA or j < nB:
        if j >= nB or (i < nA and ua[i + 1] <= ub[j + 1]):
            faces.append(P.face([A[i % nA], A[(i + 1) % nA], B[(j0 + j) % nB]], slot)); i += 1
        else:
            faces.append(P.face([A[i % nA], B[(j0 + j) % nB], B[(j0 + j + 1) % nB]], slot)); j += 1
    return faces


def leaf_cluster(c, D, seed, H=0.80, widest=0.40, noise=0.035, sub=2, under_k=0.85, up=0.6, down=-0.2, Dy=None):
    """LEAF CLUSTER v2 (PLT-01): faceted domed foliage drop from a full ico sphere (sub 2 = 80 tris), re-profiled
    (widest ring at `widest` of the height, domed top, rounded underside), +-noise per vertex (fixed seed).
    Width ~D (Dy: other width along Y, STORE rework: elongated edging cushions), height H*D, centre c = mid-height.
    Face slot by normal: up -> LEAF_UP, side -> LEAF, down -> LEAF_DN."""
    rnd = random.Random(seed); Dy = D if Dy is None else Dy
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(0, TAU), 3, 'Z'))
    for v in bm.verts:
        zo = max(-1.0, min(1.0, v.co.z)); ro = math.sqrt(max(0.0, 1 - zo * zo)); az = math.atan2(v.co.y, v.co.x)
        if zo >= 0: f, r = widest + (1 - widest) * zo, ro
        else: f, r = widest * (1 + zo), ro * (1 - (1 - under_k) * (-zo))
        n = Vector([rnd.uniform(-noise, noise) for _ in range(3)])
        v.co = Vector((r * math.cos(az) * D / 2, r * math.sin(az) * Dy / 2, (f - 0.5) * H * D)) + n + Vector(c)
    bm.normal_update()
    slots = [LEAF_UP if f.normal.z > up else (LEAF_DN if f.normal.z < down else LEAF) for f in bm.faces]
    return bm, slots


def inside(bvh, q):
    n_hit = 0; o = Vector(q)
    for _ in range(12):
        h = bvh.ray_cast(o + Vector((0, 0, 1e-5)), Vector((0, 0, 1)))
        if h[0] is None: break
        n_hit += 1; o = h[0]
    return n_hit % 2 == 1


# ============ primitives ============
def block(P, cname, x0, x1, y0, y1):
    """hewn stone block: closed box on the ground, flat light top (F-15), sides and bottom stone (F-14)"""
    bm = P.bm
    V = [bm.verts.new((x, y, z)) for z in (0.0, BH) for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [P.face([V[3], V[2], V[1], V[0]], STONE), P.face([V[4], V[5], V[6], V[7]], STONE_L)]
    for k in range(4):
        k1 = (k + 1) % 4
        f.append(P.face([V[k], V[k1], V[4 + k1], V[4 + k]], STONE))
    P.comp.append((cname, f, True))


def border_blocks():
    """[(name, x0, x1, y0, y1)] of the 12 blocks; outer faces exactly on X +-1.0 / Y +-0.5"""
    out = []
    for side, lens, y0, y1 in (('S', LONG_S, -HY, -HY + BW), ('N', LONG_N, HY - BW, HY)):
        x = -HX
        for i, L in enumerate(lens):
            out.append((f'Block_{side}{i}', x, x + L, y0, y1)); x += L + JOINT
        assert abs(x - JOINT - HX) < 1e-9, (side, x)
    ys = -HY + BW + JOINT
    for side, lens, x0, x1 in (('W', SHORT_W, -HX, -HX + BW), ('E', SHORT_E, HX - BW, HX)):
        y = ys
        for i, L in enumerate(lens):
            out.append((f'Block_{side}{i}', x0, x1, y, y + L)); y += L + JOINT
        assert abs(y - JOINT - (HY - BW - JOINT)) < 1e-9, (side, y)
    return out


def backing(P):
    """joint backing ring: closed rectangular ring with a trapezoid section (top edges on the kerb faces, BACK_TOP;
    bottom edges BACK_BOT), z BACK_Z0..BACK_Z1 (32 tris). Slot STONE everywhere: in a joint it reads as a grey line."""
    def rect(d): return [(-HX + d, -HY + d), (HX - d, -HY + d), (HX - d, HY - d), (-HX + d, HY - d)]
    Vo0 = [P.bm.verts.new((x, y, BACK_Z0)) for x, y in rect(BACK_BOT[0])]
    Vo1 = [P.bm.verts.new((x, y, BACK_Z1)) for x, y in rect(BACK_TOP[0])]
    Vi0 = [P.bm.verts.new((x, y, BACK_Z0)) for x, y in rect(BACK_BOT[1])]
    Vi1 = [P.bm.verts.new((x, y, BACK_Z1)) for x, y in rect(BACK_TOP[1])]
    f = []
    for k in range(4):
        k1 = (k + 1) % 4
        f += [P.face([Vo0[k], Vo0[k1], Vo1[k1], Vo1[k]], STONE), P.face([Vi0[k1], Vi0[k], Vi1[k], Vi1[k1]], STONE),
              P.face([Vo1[k], Vo1[k1], Vi1[k1], Vi1[k]], STONE), P.face([Vo0[k1], Vo0[k], Vi0[k], Vi0[k1]], STONE)]
    P.comp.append(('Backing', f, False))


def soil_tris():
    """faceted mound: CDT of the rim polygon + interior points -> (points xyz, triangles, rim indices)"""
    pts = SOIL_RIM_PTS + SOIL_INNER_PTS; n = len(SOIL_RIM_PTS)
    res = delaunay_2d_cdt([Vector((x, y)) for x, y, _ in pts], [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-6)
    vco, _, faces, orig, _, _ = res
    assert len(vco) == len(pts), 'CDT inserted vertices'
    m = [orig[i][0] for i in range(len(vco))]
    return pts, [tuple(m[i] for i in f) for f in faces], list(range(n))


def soil(P):
    pts, tris, rim = soil_tris()
    V = [P.bm.verts.new(p) for p in pts]
    f = [P.face([V[a], V[b], V[c]], SOIL) for a, b, c in tris]
    B = [P.bm.verts.new((x, y, SOIL_Z0)) for x, y, _ in SOIL_RIM_PTS]
    n = len(rim)
    for k in range(n):
        k1 = (k + 1) % n
        f.append(P.face([V[k], V[k1], B[k1], B[k]], SOIL))
    f.append(P.face(list(reversed(B)), SOIL))
    P.comp.append(('Soil', f, False))


def soil_bvh():
    pts, tris, _ = soil_tris()
    return BVHTree.FromPolygons([Vector(p) for p in pts], [list(t) for t in tris])


def petal_rim(p, a, r, h, spin, notch_r=0.90, notch_dz=0.014):
    """8 rim points: petal tips (r, height h) alternating with notches (notch_r * r, h - notch_dz)"""
    rp, ra = ring(p + a * h, a, r, 8, spin); O = p + a * h
    return [O + (q - O) * (1.0 if k % 2 == 0 else notch_r) - (a * (0.0 if k % 2 == 0 else notch_dz))
            for k, q in enumerate(rp)], ra


def small_cup(P, p, a, spin, slot=YELLOW, depth=0.025, r=0.042, h=0.034, hc=0.014):
    """small 8-sided cup, ONE closed shell, 16 tris, Ø0.084: buried apex -> petal rim -> sunken centre"""
    a = Vector(a).normalized(); p = Vector(p)
    A = P.bm.verts.new(p - a * depth); Cv = P.bm.verts.new(p + a * hc)
    R = [P.bm.verts.new(q) for q in petal_rim(p, a, r, h, spin, notch_dz=0.010)[0]]
    return [P.face([A, R[(k + 1) % 8], R[k]], slot) for k in range(8)] + \
           [P.face([R[k], R[(k + 1) % 8], Cv], slot) for k in range(8)]


def small_cup_low(P, p, a, spin, slot=YELLOW, depth=0.025, r=0.042, h=0.030):
    """LOD1 small cup, ONE closed shell, 8 tris: buried apex -> 5-point rim (same Ø0.084) -> flat pentagon top"""
    a = Vector(a).normalized(); p = Vector(p)
    A = P.bm.verts.new(p - a * depth)
    R = [P.bm.verts.new(q) for q in ring(p + a * h, a, r, 5, spin)[0]]
    return [P.face([A, R[(k + 1) % 5], R[k]], slot) for k in range(5)] + [P.face(R, slot)]


def spike(P, base, a, L, spin, r=0.038, t_ring=0.28, depth=0.05, slot=LILAC, n=6):
    """lilac flower spike: n-sided bipyramid, ONE closed shell, 2n tris (LOD0 n=6, LOD1 n=4 with the same radius);
    lower apex buried `depth` in the foliage, widest ring at t_ring of the visible length L, tip at base + a*L"""
    a = Vector(a).normalized(); base = Vector(base)
    lo = P.bm.verts.new(base - a * depth); hi = P.bm.verts.new(base + a * L)
    Rg = [P.bm.verts.new(q) for q in ring(base + a * (L * t_ring), a, r, n, spin)[0]]
    return [P.face([lo, Rg[(k + 1) % n], Rg[k]], slot) for k in range(n)] + \
           [P.face([Rg[k], Rg[(k + 1) % n], hi], slot) for k in range(n)]


def lean_axis(dx, dy, deg):
    """bloom axis tilted `deg` from vertical, outwards from the cushion centre (all sides get open blooms)"""
    out = Vector((dx, dy, 0.0))
    if out.length < 1e-6: return Vector((0, 0, 1))
    out.normalize(); g = math.radians(deg)
    return (Vector((0, 0, 1)) * math.cos(g) + out * math.sin(g)).normalized()


# ============ planting layout (computed once, emitted into any Part): LOD0 and authored LOD1 ============
def plan_planting():
    """returns (drops, prims) for LOD0 and (drops1, prims1) for LOD1. drops [(name, verts, faces, slots)],
    prims [(name, kind, args)]. LOD1: sub-2 drops -> sub-1 drops (same seed, size), every flower re-seated on the LOD1
    drop surface (no floating or buried blooms), cups 16 -> 8 tris, spikes 12 -> 8 tris (same radius: no hair lines)."""
    sb = soil_bvh(); down = Vector((0, 0, -1)); warn = []
    D0, P0, D1, P1 = [], [], [], []
    def soil_z(x, y): return sb.ray_cast(Vector((x, y, 1.0)), down)[0].z
    def drop(name, x, y, D, H, seed, sub, sub1, sink, noise, widest=0.40, Dy=None):
        c = Vector((x, y, soil_z(x, y) - sink + 0.5 * H * D)); out = []
        for s, lst in ((sub, D0), (sub1, D1)):
            bm, slots = leaf_cluster(c, D, seed, H=H, widest=widest, noise=noise, sub=s, Dy=Dy)
            out.append(BVHTree.FromBMesh(bm)); bm.verts.index_update()
            lst.append((name, [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], slots))
            bm.free()
        return out
    def hit(bvh, x, y):
        h = bvh.ray_cast(Vector((x, y, 2.0)), down)[0]
        assert h is not None, ('no drop surface at', x, y)
        return h
    def cups(nm, bvhs, x, y, offs, slot, tilt=25):
        for bi, (dx, dy) in enumerate(offs):
            a = lean_axis(dx, dy, tilt if (dx or dy) else 0)
            for lod, (bvh, lst, kind) in enumerate(((bvhs[0], P0, 'small'), (bvhs[1], P1, 'small1'))):
                p = hit(bvh, x + dx, y + dy)
                lst.append((f'Cup_{nm}{bi}', kind, (p, a, math.radians(13 * bi + 7 * len(lst)), slot)))
                if not inside(bvh, p - a * 0.02): warn.append(f'cup {nm}{bi} LOD{lod} apex outside its drop')
    # low edging rows (elongated cushions overlapping along X, small y / size jitter so the band is not a grid)
    for side in (-1, 1):
        for i, x in enumerate(ROW_X):
            nm = f'{"F" if side < 0 else "B"}{i}'; jy, jd = ROW_JIT[i if side < 0 else 6 - i]
            y = side * (ROW_Y - abs(jy))                 # jitter only inwards (kerb clearance kept)
            bv = drop(f'Cushion_{nm}', x, y, CUSH_D + jd, CUSH_H, 100 + 10 * (side > 0) + i, 1, 1, CUSH_SINK, 0.010,
                      CUSH_W, CUSH_DY)
            offs = [(dx, dy * side) for dx, dy in CUP_OFFS]
            cups(nm, bv, x, y, offs, ROW_CUPS[side][i % 2])
    # low centre cushions between the accents
    for x, slot, seed in MIDS:
        nm = f'M{"L" if x < 0 else "R"}'
        bv = drop(f'Cushion_{nm}', x, 0.0, 0.26, CUSH_H, seed, 1, 1, CUSH_SINK, 0.010, CUSH_W, 0.24)
        cups(nm, bv, x, 0.0, [(0.0, 0.0)], slot)
    # 3 tall lupin accents
    for ai, (x, tip, seed) in enumerate(ACCENTS):
        bv = drop(f'Accent_{ai}', x, 0.0, ACC_D, ACC_H, seed, 2, 1, DROP_SINK, 0.02)
        offs = [(0.0, 0.0)] + [(ACC_RING * math.cos(math.radians(az)), ACC_RING * math.sin(math.radians(az)))
                               for az in (-60 + 30 * ai, 30 + 30 * ai, 120 + 30 * ai, 210 + 30 * ai)]
        for bi, (dx, dy) in enumerate(offs):
            lean = Vector((dx * 1.6, dy * 1.6, 1.0)).normalized()
            tip_z = tip - (0.0 if bi == 0 else (0.06, 0.10, 0.08, 0.09)[bi - 1])
            for lod, (bvh, lst, n) in enumerate(((bv[0], P0, 6), (bv[1], P1, 4))):
                p = hit(bvh, x + dx, dy)
                L = (tip_z - p.z) / lean.z
                lst.append((f'Spike_{ai}{bi}', 'spike', (p, lean, L, math.radians(10 * bi), 0.038, 0.28, 0.05, LILAC, n)))
                if not inside(bvh, p - lean * 0.04): warn.append(f'spike {ai}{bi} LOD{lod} base outside its drop')
    for w in warn: print('  WARNING', w)
    return D0, P0, D1, P1


def emit_drops(P, drops):
    for nm, vs, fs, slots in drops:
        V = [P.bm.verts.new(v) for v in vs]
        P.comp.append((nm, [P.face([V[i] for i in f], s) for f, s in zip(fs, slots)], False))


def emit_flowers(P, prims):
    for nm, kind, args in prims:
        if kind == 'small': f = small_cup(P, *args)
        elif kind == 'small1': f = small_cup_low(P, *args)
        else: f = spike(P, *args)
        P.comp.append((nm, f, False))


# ============ parts (objects) ============
# base: one mesh (blocks + backing + soil). _Planted: role parts (names kept from the first export); each part has an
# authored LOD1 "<part>_Low1" (direct root child, PackPrefabBuilder re-parents it). Kerb, backing and soil LOD1 =
# exact LOD0 copies (snap faces identical in LOD1), Foliage/Flowers LOD1 = the simplified planting of plan_planting().
PLANTED_PARTS = {'Border_S': lambda n: n.startswith('Block_S'), 'Border_N': lambda n: n.startswith('Block_N'),
                 'Border_Ends': lambda n: n[:7] in ('Block_W', 'Block_E')}


def gen_bed(P, pick=lambda n: True, with_soil=True, with_backing=None):
    for nm, x0, x1, y0, y1 in border_blocks():
        if pick(nm): block(P, nm, x0, x1, y0, y1)
    if with_soil if with_backing is None else with_backing: backing(P)
    if with_soil: soil(P)


def to_obj(P, oname, coll, mat, root):
    """pc.to_object without the per-part comp_checks (checks run on the whole model, see build())"""
    bm = P.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.smooth = False; uv = pc.cell_uv(f[P.slot])
        for lp in f.loops: lp[uvl].uv = uv
    me = bpy.data.meshes.new(oname); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(oname, me); coll.objects.link(ob); ob.parent = root
    return ob


def part_tris(P):
    out = {}
    for nm, fs, _ in P.comp:
        k = nm.split('_')[0]; out[k] = out.get(k, 0) + sum(len(f.verts) - 2 for f in fs)
    return out


def clear_own():
    coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
    sc = bpy.context.scene
    cv = bpy.data.collections.get(COLL_VAR) or bpy.data.collections.new(COLL_VAR)
    if LIVE:                                   # live: variant nested in the item collection
        if coll.name not in sc.collection.children: sc.collection.children.link(coll)
        if cv.name not in coll.children: coll.children.link(cv)
    else:                                      # headless: both top level (make_lod1 loads each collection by name)
        for c in (coll, cv):
            if c.name not in sc.collection.children: sc.collection.children.link(c)
    for c in (coll, cv):
        for o in list(c.objects):
            d = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if isinstance(d, bpy.types.Mesh) and d.users == 0: bpy.data.meshes.remove(d)
    if bpy.app.background and not LIVE:        # factory-startup scene: drop the default cube/light/camera
        keep = set(coll.objects) | set(cv.objects)
        for o in list(sc.objects):
            if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    return coll, cv


def atlas_and_material():
    """reuse the shared atlas F PNG (never rewritten here) and M_Garden_Flora (created only when missing)"""
    path = os.path.join(ART, 'Textures', ATLAS_TEX)
    img = bpy.data.images.get(ATLAS_TEX)
    if img is None: img = bpy.data.images.load(path, check_existing=True)
    px = list(img.pixels); W_, H_ = img.size
    lin = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    bad = []
    for s, hx in enumerate(PAL_F):
        col, row = s % 4, s // 4; x = int((col + 0.5) * W_ / 4); y = int(H_ - (row + 0.5) * H_ / 4)
        got = px[(y * W_ + x) * 4:(y * W_ + x) * 4 + 3]
        if max(abs(a - b) for a, b in zip(got, lin(hx))) > 2 / 255: bad.append((s, hx, [round(g * 255) for g in got]))
    print('  atlas', bpy.path.abspath(img.filepath), tuple(img.size), 'palette mismatches', bad)
    mat = bpy.data.materials.get(ATLAS_MAT)
    if mat is None:
        mat = pc.material(ATLAS_MAT, img)
        next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = 0.85
    return img, mat


# ============ checks ============
def world_pts(objs):
    return [o.matrix_world @ v.co for o in objs if o.type == 'MESH' for v in o.data.vertices]


def bbox(objs):
    pts = world_pts(objs)
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def all_coplanar(objs):
    """coplanar overlapping face pairs on all parts merged (also catches overlaps between part objects)"""
    me = bpy.data.meshes.new('TMP_FLB01_cop'); bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH': continue
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        tm = bpy.data.meshes.new('TMP_FLB01_part'); t.to_mesh(tm); t.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('TMP_FLB01_cop', me)
    n, s = pc.coplanar_overlaps(ob)
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
    return n


def snap_checks(base_objs, var_objs, var_plants):
    """SNAP contract: footprint on the 1.0 grid, border top 0.25, soil <= 0.20, beds touching along X and Y without
    overlap, plants inside the footprint (margin 0.02) and below 0.70"""
    tol = 0.001; ok_all = True
    def say(ok, msg):
        nonlocal ok_all; ok_all &= ok; print(('  SNAP OK   ' if ok else '  SNAP FAIL ') + msg)
    for label, objs in (('base', base_objs), ('planted', var_objs)):
        lo, hi = bbox(objs)
        say(abs(lo[0] + HX) <= tol and abs(hi[0] - HX) <= tol and abs(lo[1] + HY) <= tol and abs(hi[1] - HY) <= tol
            and abs(lo[2]) <= 1e-6, f'{label}: footprint x {lo[0]:.4f}..{hi[0]:.4f} y {lo[1]:.4f}..{hi[1]:.4f} min z {lo[2]:.4f}')
        for ax, step, nm in ((0, 2.0, 'X (end to end, +2.0)'), (1, 1.0, 'Y (side by side, +1.0)')):
            gap = (lo[ax] + step) - hi[ax]
            say(abs(gap) <= tol, f'{label} | {label} along {nm}: gap {gap:+.4f} (touch, no overlap)')
    lo_b, hi_b = bbox(base_objs); lo_v, hi_v = bbox(var_objs)
    gap = (lo_v[0] + 2.0) - hi_b[0]
    say(abs(gap) <= tol, f'base | planted along X (+2.0): gap {gap:+.4f}')
    gap = (lo_v[1] + 1.0) - hi_b[1]
    say(abs(gap) <= tol, f'base | planted along Y (+1.0): gap {gap:+.4f}')
    say(abs(hi_b[2] - BH) <= tol, f'border top {hi_b[2]:.4f} (contract 0.25)')
    sz = max(p[2] for p in SOIL_RIM_PTS + SOIL_INNER_PTS)
    say(sz <= SOIL_CROWN + 1e-9 and abs(sz - SOIL_CROWN) <= tol, f'soil crown {sz:.3f} (contract 0.20, below the border top)')
    lo_p, hi_p = bbox(var_plants)
    m = min(HX - max(abs(lo_p[0]), abs(hi_p[0])), HY - max(abs(lo_p[1]), abs(hi_p[1])))
    say(m >= PLANT_MARGIN - 1e-6 and hi_p[2] <= H_MAX + tol,
        f'planting x {lo_p[0]:.3f}..{hi_p[0]:.3f} y {lo_p[1]:.3f}..{hi_p[1]:.3f} top {hi_p[2]:.3f} | margin to the outer face {m:.3f} (>= 0.02)')
    for nm, x0, x1, y0, y1 in border_blocks():
        outer = [abs(c) for c in (x0, x1, y0, y1)]
        if not any(abs(c - HX) < 1e-9 or abs(c - HY) < 1e-9 for c in outer): say(False, f'{nm} has no outer face on the footprint')
    print('  SNAP', 'ALL OK' if ok_all else 'FAILED')
    return ok_all


def plants_vs_border(drops, prims):
    """planting shells that intersect a border block (should be none: plants grow from the soil, not through stones)"""
    Pb = Part('chk_b'); gen_bed(Pb, with_soil=False); Pb.bm.verts.index_update()
    pos = [v.co.copy() for v in Pb.bm.verts]
    bt = BVHTree.FromPolygons(pos, [[v.index for v in f.verts] for f in Pb.bm.faces]); Pb.bm.free()
    Pp = Part('chk_p'); emit_drops(Pp, drops); emit_flowers(Pp, prims); Pp.bm.verts.index_update()
    pos = [v.co.copy() for v in Pp.bm.verts]; hits = []
    for nm, fs, _ in Pp.comp:
        t = BVHTree.FromPolygons(pos, [[v.index for v in f.verts] for f in fs])
        if t.overlap(bt): hits.append(nm)
    Pp.bm.free()
    print('  planting shells touching the border blocks:', hits)
    return hits


def planted_parts(cv, mat, vroot, drops, prims, suf=''):
    """_Planted role parts (LOD0: suf '', LOD1: suf '_Low1'); kerb, backing and soil identical in both LODs"""
    obs = {}
    for pn, pick in PLANTED_PARTS.items():
        P = Part(pn); gen_bed(P, pick, with_soil=False); obs[pn] = to_obj(P, f'{NAME}{VAR}_{pn}{suf}', cv, mat, vroot)
    P = Part('Backing'); backing(P); obs['Backing'] = to_obj(P, f'{NAME}{VAR}_Backing{suf}', cv, mat, vroot)
    P = Part('Soil'); soil(P); obs['Soil'] = to_obj(P, f'{NAME}{VAR}_Soil{suf}', cv, mat, vroot)
    P = Part('Foliage'); emit_drops(P, drops); obs['Foliage'] = to_obj(P, f'{NAME}{VAR}_Foliage{suf}', cv, mat, vroot)
    P = Part('Flowers'); emit_flowers(P, prims); obs['Flowers'] = to_obj(P, f'{NAME}{VAR}_Flowers{suf}', cv, mat, vroot)
    return obs


def whole_checks(label, drops, prims):
    print(f'CHECK {label} (blocks + backing + soil + planting):')
    Pc = Part(label); gen_bed(Pc); emit_drops(Pc, drops); emit_flowers(Pc, prims); pt = part_tris(Pc)
    bmesh.ops.recalc_face_normals(Pc.bm, faces=Pc.bm.faces)
    c = pc.comp_checks(Pc, mirror_skip=tuple(n for n, _, _ in Pc.comp)); Pc.bm.free()
    return c, pt


def build():
    coll, cv = clear_own()
    img, mat = atlas_and_material()
    drops, prims, drops1, prims1 = plan_planting()
    # --- whole-model checks (one Part each: blocks + backing + soil + planting, so contacts between parts are counted)
    print('CHECK base (blocks + backing + soil):')
    Pc = Part('Base'); gen_bed(Pc); pt_base = part_tris(Pc)
    Pc.bm.normal_update(); bmesh.ops.recalc_face_normals(Pc.bm, faces=Pc.bm.faces)
    cb = pc.comp_checks(Pc, mirror_skip=tuple(n for n, _, _ in Pc.comp)); Pc.bm.free()
    cv_, pt_var = whole_checks('Planted', drops, prims)
    cv1, pt_var1 = whole_checks('Planted_Low1', drops1, prims1)
    pvb = plants_vs_border(drops, prims); pvb1 = plants_vs_border(drops1, prims1)
    # --- base: one mesh
    root = bpy.data.objects.new(NAME, None); coll.objects.link(root)
    P = Part('Body'); gen_bed(P); ob = to_obj(P, NAME + '_Body', coll, mat, root)
    # --- _Planted: role parts + authored LOD1 parts
    vroot = bpy.data.objects.new(NAME + VAR, None); cv.objects.link(vroot)
    vobs = planted_parts(cv, mat, vroot, drops, prims)
    lobs = planted_parts(cv, mat, vroot, drops1, prims1, '_Low1')
    bpy.context.view_layer.update()
    print('REPORT base:'); tot = pc.report({'Body': ob})
    print(f'  budget {BUDGET} ->', 'OK' if tot <= BUDGET else f'x{tot / BUDGET:.2f}', '| parts', pt_base)
    print('REPORT planted LOD0:'); tot_v = pc.report(vobs)
    print(f'  budget {BUDGET_VAR} ->', 'OK' if tot_v <= BUDGET_VAR else f'x{tot_v / BUDGET_VAR:.2f}', '| parts', pt_var)
    print('REPORT planted LOD1:'); tot_l = pc.report(lobs)
    print(f'  LOD1 {tot_l} = {100 * tot_l / tot_v:.0f}% of LOD0 | parts', pt_var1)
    print('  flowers:', {k: sum(1 for _, kk, _ in prims if kk == k) for k in ('small', 'spike')},
          'drops', len(drops))
    n_cop = all_coplanar([ob]); n_cop_v = all_coplanar(list(vobs.values())); n_cop_l = all_coplanar(list(lobs.values()))
    snap = snap_checks([ob], list(vobs.values()), [vobs['Foliage'], vobs['Flowers']])
    snap1 = snap_checks([ob], list(lobs.values()), [lobs['Foliage'], lobs['Flowers']])
    print(f'SUMMARY base: tris {tot}/{BUDGET} nonmanifold {cb["nonmanifold"]} loose {cb["loose"]} degenerate {cb["degenerate"]} '
          f'coplanar {n_cop} problems {cb["problems"]}')
    print(f'SUMMARY planted LOD0: tris {tot_v}/{BUDGET_VAR} nonmanifold {cv_["nonmanifold"]} loose {cv_["loose"]} '
          f'degenerate {cv_["degenerate"]} coplanar {n_cop_v} problems {cv_["problems"]} plants-in-border {pvb} SNAP {"OK" if snap else "FAIL"}')
    print(f'SUMMARY planted LOD1: tris {tot_l} ({100 * tot_l / tot_v:.0f}%) nonmanifold {cv1["nonmanifold"]} loose {cv1["loose"]} '
          f'degenerate {cv1["degenerate"]} coplanar {n_cop_l} problems {cv1["problems"]} plants-in-border {pvb1} SNAP {"OK" if snap1 else "FAIL"}')
    return coll, cv, root, ob, vroot, vobs, lobs, img, mat


def geom_dump(obs, path):
    allv, allf = [], []
    for ob in obs:
        me = ob.data; uv = me.uv_layers.active.data
        vs = sorted(tuple(round(c, 5) for c in (ob.matrix_world @ v.co)) for v in me.vertices)
        fs = sorted((tuple(sorted(tuple(round(c, 5) for c in (ob.matrix_world @ me.vertices[i].co)) for i in p.vertices)),
                     tuple(round(c, 4) for c in uv[p.loop_start].uv)) for p in me.polygons)
        allv.append(vs); allf.append(fs)
    h = hashlib.sha1(json.dumps([allv, allf]).encode()).hexdigest()
    with open(path, 'w') as f: json.dump(dict(verts=[len(v) for v in allv], faces=[len(x) for x in allf], sha1=h), f)
    print('  geometry dump', path, [len(v) for v in allv], 'verts', [len(x) for x in allf], 'faces sha1', h)
    return h


# ---------------- renders (temporary scene: the open scene and its settings are not touched; copied from PLT-01) ----------------
def render(objs, out, view_dir, res=(1280, 800), fill_w=0.62, fill_h=0.9, lens=70, bg=(0xC8, 0xCC, 0xD4), frame=None):
    """frame: objects that set the camera framing (default objs) - LOD0 | LOD1 pairs use the same camera"""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.data.scenes.new('TMP_FLB01_Render')
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    tc = bpy.data.collections.new('TMP_FLB01_Objects'); sc.collection.children.link(tc)
    for o in objs: tc.objects.link(o)
    lin = lambda c: ((c / 255) / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4
    w = bpy.data.worlds.new('TMP_FLB01_World'); w.use_nodes = True; nt = w.node_tree
    wo = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); bgn = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bgn.inputs['Color'].default_value = (lin(bg[0]), lin(bg[1]), lin(bg[2]), 1)
    amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs['Color'].default_value = (0.85, 0.88, 0.95, 1)
    amb.inputs['Strength'].default_value = 0.65
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(amb.outputs[0], mix.inputs[1])
    nt.links.new(bgn.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], wo.inputs['Surface']); sc.world = w
    tmp = []
    def sun(nm, rot, e, col, shadow=True):
        ld = bpy.data.lights.new(nm, 'SUN'); ld.energy = e; ld.color = col; ld.angle = math.radians(28); ld.use_shadow = shadow
        o = bpy.data.objects.new(nm, ld); o.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(o)
        tmp.append(o)
    sun('TMP_FLB01_Sun', (40, 0, -35), 3.2, (1, 0.96, 0.88))
    sun('TMP_FLB01_Fill', (65, 0, 150), 0.8, (0.9, 0.93, 1.0), False)
    cd = bpy.data.cameras.new('TMP_FLB01_Cam')
    if lens: cd.lens = lens
    else: cd.type = 'ORTHO'; cd.ortho_scale = 1.0                   # lens=None: orthographic (reference sheet comparison)
    cam = bpy.data.objects.new('TMP_FLB01_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; tmp.append(cam)
    pts = world_pts(frame or objs)
    target = Vector((0, 0, (min(p.z for p in pts) + max(p.z for p in pts)) / 2)); dv = Vector(view_dir).normalized()
    def place(d):
        loc = target + dv * d; q = (target - loc).to_track_quat('-Z', 'Y')
        cam.matrix_world = Matrix.Translation(loc) @ q.to_matrix().to_4x4()
        cs = [world_to_camera_view(sc, cam, p) for p in pts]
        return min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs)
    d = 8.0
    for _ in range(30):
        x0, x1, y0, y1 = place(d); k = max((x1 - x0) / fill_w, (y1 - y0) / fill_h)
        if lens: d *= k
        else: cd.ortho_scale *= k
    x0, x1, y0, y1 = place(d)
    asp = res[1] / res[0]
    cd.shift_x = (x0 + x1) / 2 - 0.5; cd.shift_y = ((y0 + y1) / 2 - 0.5) * asp
    sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True, scene=sc.name)
    for o in tmp:
        dat = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(dat, bpy.types.Light): bpy.data.lights.remove(dat)
        else: bpy.data.cameras.remove(dat)
    bpy.data.collections.remove(tc); bpy.data.scenes.remove(sc); bpy.data.worlds.remove(w)
    print('  render', out)


def sheet(sets, out, views, res=(560, 360), lens=None, fill=0.86):
    """grid sheet: one row per (label, objs, frame) set, one column per (label, view_dir); tiles rendered with render()
    to CHECK_DIR/_tile.png and composed with numpy (row 0 at the top). Check renders only, never into art/."""
    import numpy as np
    rows = []
    for si, (slab, objs, frame) in enumerate(sets):
        row = []
        for vi, (vlab, v) in enumerate(views):
            tp = os.path.join(CHECK_DIR, '_tile.png')
            render(objs, tp, v, res=res, fill_w=fill, fill_h=fill, lens=lens, frame=frame)
            im = bpy.data.images.load(tp); a = np.array(im.pixels[:], dtype=np.float32).reshape(res[1], res[0], 4)
            bpy.data.images.remove(im); row.append(a)
        rows.append(np.concatenate(row, axis=1))
    g = np.concatenate(rows[::-1], axis=0)        # Blender pixel rows start at the bottom
    H, W = g.shape[:2]
    im = bpy.data.images.new('TMP_sheet', W, H, alpha=True); im.pixels[:] = g.ravel()
    im.filepath_raw = out; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    print('  sheet', out, '| rows', [r[0] for r in sets], '| cols', [v[0] for v in views])


def save_lib(path, coll, mat, img):
    data = {coll, mat, img} | set(coll.objects) | {o.data for o in coll.objects if o.data}
    bpy.data.libraries.write(path, data, fake_user=True, path_remap='RELATIVE')
    print('lib blend', path)


def export_keep_selection(name, coll, root, fbx):
    """pc.export changes the selection: restore the owner's selection and active object afterwards (live)"""
    vl = bpy.context.view_layer
    sel = [o for o in vl.objects if o.select_get()]; act = vl.objects.active
    try:
        return pc.export(name, coll, root, fbx)
    finally:
        for o in vl.objects: o.select_set(o in sel)
        vl.objects.active = act


# reference: long side to the camera, left end visible (camera at front-left), ~30 deg above, near-orthographic
VIEW_REF = (-0.36, -1.0, 0.62)
VIEW_PREVIEW = (-0.55, -1.0, 0.68)            # series preview 3/4 (~30 deg), same side as the reference

VIEWS6 = [('front', (0, -1, 0.10)), ('back', (0, 1, 0.10)), ('left', (-1, 0, 0.10)), ('right', (1, 0, 0.10)),
          ('top', (0, -0.02, 1)), ('3/4', VIEW_PREVIEW)]

if MODE == 'verify':
    for suf in ('', VAR): pc.verify(os.path.join(ART, 'Meshes', NAME + suf + '.fbx'))
else:
    coll, cv, root, ob, vroot, vobs, lobs, img, mat = build()
    os.makedirs(CHECK_DIR, exist_ok=True)
    tag = 'live' if LIVE else 'headless'
    base_objs = [root, ob]; var_objs = [vroot] + list(vobs.values()); low_objs = [vroot] + list(lobs.values())
    if MODE == 'build':
        render(base_objs, os.path.join(CHECK_DIR, f'FLB-01_ref_{tag}.png'), VIEW_REF, res=(1254, 1254), fill_w=0.84, fill_h=0.84, lens=None)
        render(var_objs, os.path.join(CHECK_DIR, f'FLB-01P_ref_{tag}.png'), VIEW_REF, res=(1254, 1254), fill_w=0.84, fill_h=0.84, lens=None)
        render(base_objs, os.path.join(CHECK_DIR, f'FLB-01_34_{tag}.png'), VIEW_PREVIEW)
        render(var_objs, os.path.join(CHECK_DIR, f'FLB-01P_34_{tag}.png'), VIEW_PREVIEW)
        render(base_objs, os.path.join(CHECK_DIR, f'FLB-01_thumb_{tag}.png'), VIEW_PREVIEW, res=(128, 128), fill_w=0.88, fill_h=0.88)
        render(var_objs, os.path.join(CHECK_DIR, f'FLB-01P_thumb_{tag}.png'), VIEW_PREVIEW, res=(128, 128), fill_w=0.88, fill_h=0.88)
    if MODE == 'views':
        sheet([('base', base_objs, None), ('planted LOD0', var_objs, None), ('planted LOD1', low_objs, var_objs)],
              os.path.join(CHECK_DIR, f'FLB-01_views_{tag}.png'), VIEWS6)
        sheet([('LOD0', var_objs, var_objs), ('LOD1', low_objs, var_objs)], os.path.join(CHECK_DIR, f'FLB-01_lod_{tag}.png'),
              [('3/4', VIEW_PREVIEW), ('front', (0, -1, 0.25))], res=(1000, 640), lens=70, fill=0.9)
    if MODE == 'export':
        for sub in ('Meshes', 'Blend', 'Previews'): os.makedirs(os.path.join(ART, sub), exist_ok=True)
        fbx = export_keep_selection(NAME, coll, root, os.path.join(ART, 'Meshes', NAME + '.fbx'))
        fbx_v = export_keep_selection(NAME + VAR, cv, vroot, os.path.join(ART, 'Meshes', NAME + VAR + '.fbx'))
        save_lib(os.path.join(ART, 'Blend', NAME + '.blend'), coll, mat, img)
        save_lib(os.path.join(ART, 'Blend', NAME + VAR + '.blend'), cv, mat, img)
        render(base_objs, os.path.join(ART, 'Previews', PREVIEW), VIEW_PREVIEW)
        pc.verify(fbx); pc.verify(fbx_v)
    if MODE in ('export', 'dump'):
        geom_dump([ob] + list(vobs.values()) + list(lobs.values()),
                  os.path.join(CHECK_DIR, 'geom_live.json' if LIVE else 'geom_headless.json'))
