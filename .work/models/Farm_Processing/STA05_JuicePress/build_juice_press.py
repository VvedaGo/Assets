# STA-05 Basket fruit press (central screw, tripod) -> FMS_Workshop_STA_05, pack hero. Redesign 2026-12-03.
# Headless: blender --background --factory-startup --python build_juice_press.py [-- check]
#   no args  : build + checks + motion checks + FBX + .fbm + library .blend + preview
#   -- check : build + checks + draft render to %TEMP% only
# Then rebuild LOD1:  ... --python Tools/blender/make_lod1.py -- --art <repo>/art/Farm_Processing FMS_Workshop_STA_05
import bpy, math, os, sys, tempfile
from pathlib import Path
from mathutils import Vector, Matrix
sys.dont_write_bytecode = True                 # no __pycache__ in _common / Tools
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_common'))
import station_kit as kit
import station_render
from station_kit import *
import pack_shapes as ps

NAME = 'FMS_Workshop_STA_05'
# 13 juice, 14 juice dark, 15 apple green
st = kit.Station(NAME, 'STA05', ('#F2921E', '#E07B12', '#93B14B'), Path(__file__).resolve().parent)
JUICE, JUICE_D, GREEN = X13, X14, X15

# ---------------- dimensions (m), front = -Y, screw axis = root axis ----------------
LEG_ANG = (90, 210, 330)
DECK_Z0, DECK_Z1 = 0.38, 0.462
FLOOR = 0.505                              # tray floor (top)
N = 16                                     # staves / hoop facets
BK_RO, BK_RI, BK_Z1 = 0.300, 0.270, 0.985
STAVE_W = 0.081
HOOPS = ((0.560, 0.612), (0.862, 0.914))
PL_R, PL_HOLE, PL_Z0, PL_Z1 = 0.255, 0.062, 1.052, 1.107
NUT_Z0, NUT_Z1, BAR_Z = 1.238, 1.362, 1.305
SP_R, SP_r, PITCH = 0.050, 0.037, 0.064
SP_TOP = 1.575
TRAVEL = 0.210                             # plate + nut travel down
JUG = (0.0, -0.600)

def u(a): return Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))

# ---------------- frame: tripod, deck, red tray, spout, fixed spindle ----------------
def build_frame():
    P = Part('Frame')
    revolve(P, 'deck', [(DECK_Z0, 0.420), (DECK_Z1 - 0.014, 0.420), (DECK_Z1, 0.404)], 16,
            lambda j, k: WOOD if j == 1 else WOOD_M, cap0=WOOD_M, cap1=WOOD)
    for a in LEG_ANG:
        d = u(a); side = Vector((-d.y, d.x, 0))
        leg(P, d * 0.475, d * 0.335 + Vector((0, 0, 0.415)), 0.135, 0.112)
        beam(P, 'head', d * 0.300 + Vector((0, 0, 0.420)), d * 0.458 + Vector((0, 0, 0.420)), 0.125, 0.105, WOOD, ch=0.014)
        sweep(P, 'redcap', d * 0.452 + Vector((0, 0, 0.420)), d * 0.474 + Vector((0, 0, 0.420)), chamf_rect(0.058, 0.058, 0.008),
              [(0, 1, 0), (1, 1, 0.005)], RED, RED, RED, ref=(0, 0, 1))
        beam(P, 'spoke', Vector((0, 0, 0.150)), d * 0.420 + Vector((0, 0, 0.150)), 0.050, 0.062, WOOD_D, ch=0.008)
    revolve(P, 'hub', [(0.100, 0.072), (0.112, 0.086), (0.188, 0.086), (0.200, 0.072)], 6, WOOD_M, cap0=WOOD_M, cap1=WOOD)
    rod(P, 'pillar', (0, 0, 0.195), (0, 0, 0.386), 0.070, WOOD_D, n=6)
    # red painted iron tray with a rolled lip
    ps.shell(P, 'tray', [(0.461, 0.392), (0.532, 0.426), (0.546, 0.446), (0.574, 0.446), (0.574, 0.408), (FLOOR, 0.388)], 16,
             lambda j, k: (RED, RED, RED, RED, RED_D)[j], RED_D, RED_D, ground=False)
    # spout: open U channel through the front of the tray
    prof = [(-.056, -.016), (.056, -.016), (.056, .034), (.038, .034), (.038, 0), (-.038, 0), (-.038, .034), (-.056, .034)]
    sweep(P, 'spout', (0, -0.400, 0.514), (0, -0.582, 0.478), prof, [(0, 1, 0), (1, 1, 0)], METAL, METAL_L, METAL_L, ref=(1, 0, 0))
    # fixed central screw: plain shank inside the fruit, helical thread above, hex cap
    rod(P, 'shank', (0, 0, 0.470), (0, 0, 1.090), 0.040, METAL_D, n=8)
    n = 8; z0, z1 = 1.075, SP_TOP; steps = math.ceil((z1 - z0) / (PITCH / 3)); rings = []
    for j in range(steps + 1):
        z = z0 + (z1 - z0) * j / steps; ring = []
        for k in range(n):
            a = 2 * math.pi * k / n + math.pi / n
            crest = max(0, 1 - 2 * abs((z / PITCH - a / (2 * math.pi)) % 1 - 0.5))
            r = SP_r + (SP_R - SP_r) * crest if 0 < j < steps else SP_r
            ring.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    P.loft('thread', rings, lambda j, k: METAL_D if ((z0 + (z1 - z0) * (j + .5) / steps) / PITCH - (k + 1.0) / n) % 1 < 0.3 else METAL_L,
           METAL, METAL)
    revolve(P, 'topcap', [(SP_TOP - 0.006, 0.058), (1.592, 0.058), (1.602, 0.044)], 6, METAL, cap0=METAL, cap1=METAL_L)
    return P

# ---------------- slatted basket ----------------
def build_basket():
    P = Part('Basket')
    ch = 0.010
    for k in range(N):
        a = (k + 0.5) * 360 / N; d = u(a); t = Vector((-d.y, d.x, 0)); w = STAVE_W / 2
        prof = [(BK_RI, -w), (BK_RO - ch, -w), (BK_RO, -w + ch), (BK_RO, w - ch), (BK_RO - ch, w), (BK_RI, w)]
        rings = []
        for z, s in ((FLOOR - 0.001, 0), (BK_Z1 - 0.012, 0), (BK_Z1, 0.0075)):
            rings.append([d * (r - (s if r > BK_RI + 0.001 else -s)) + t * (q * (1 - s / w)) + Vector((0, 0, z)) for r, q in prof])
        sides = {0: WOOD_M, 1: WOOD_M, 2: WOOD, 3: WOOD_M, 4: WOOD_M, 5: WOOD_D}
        P.loft('stave', rings, lambda j, kk: sides[kk] if j == 0 else CREAM_IN, WOOD_D, CREAM_IN)
    for z0, z1 in HOOPS:
        revolve(P, 'hoop', [(z0, 0.296), (z0, 0.313), (z1, 0.313), (z1, 0.296)], N, METAL_D, closed=True, phase=0.0)
        for k in (2, 5, 10, 13):                                  # rivets on stave centres
            d = u((k + 0.5) * 360 / N); zc = Vector((0, 0, (z0 + z1) / 2))
            rod(P, 'rivet', d * 0.310 + zc, d * 0.326 + zc, 0.017, METAL_L, n=6, r1=0.012)
    for k in (8, 15):                                                    # iron latch straps with pins (the basket opens)
        d = u((k + 0.5) * 360 / N)
        beam(P, 'latch', d * 0.309 + Vector((0, 0, 0.545)), d * 0.309 + Vector((0, 0, 0.932)), 0.040, 0.022, METAL, ref=(-d.y, d.x, 0), ch=0.005)
        rod(P, 'latch_pin', d * 0.316 + Vector((0, 0, 0.737)), d * 0.348 + Vector((0, 0, 0.737)), 0.022, METAL_L, n=6, r1=0.016)
    return P

# ---------------- apple mash heaped in the basket ----------------
MASH_SLOTS = (CREAM_D, RED, CREAM_IN, CREAM_D, GREEN, CREAM_IN, RED_D, CREAM_D, GREEN, CREAM_B, RED)
CHUNKS = [  # radius, angle deg, z, size, slot, rot, tilt
    (0.200, 268, 0.962, 0.050, RED, 20, 25), (0.150, 245, 0.985, 0.046, CREAM, 70, -20), (0.205, 232, 0.945, 0.042, GREEN, 15, 15),
    (0.145, 285, 0.988, 0.048, GREEN, 40, 10), (0.212, 300, 0.950, 0.046, CREAM_B, 5, -25), (0.205, 205, 0.950, 0.048, RED, 55, 20),
    (0.135, 210, 0.986, 0.040, CREAM_B, 80, 30), (0.210, 335, 0.945, 0.046, RED, 30, -15), (0.140, 320, 0.980, 0.042, CREAM, 65, 20),
    (0.200, 178, 0.940, 0.045, CREAM, 25, -20), (0.150, 150, 0.985, 0.047, RED, 45, 15), (0.205, 125, 0.945, 0.044, GREEN, 75, 25),
    (0.140, 95, 0.978, 0.043, CREAM_B, 10, -10), (0.205, 65, 0.945, 0.047, RED, 60, -25), (0.145, 35, 0.982, 0.045, GREEN, 35, 20),
    (0.215, 12, 0.945, 0.043, CREAM, 50, 15)]
TOPPERS = [(0.150, 262, GREEN), (0.165, 20, RED), (0.160, 142, CREAM)]     # tall pieces that carry the plate
MASH_TOP = PL_Z0 + 0.0008

def build_mash():
    P = Part('Mash')
    prof = [(FLOOR - 0.0015, 0.262), (0.630, 0.262), (0.760, 0.262), (0.895, 0.262), (0.950, 0.215), (0.992, 0.130), (0.982, 0.061),
            (FLOOR - 0.0015, 0.061)]
    bm = P.bm; faces = []
    R = [[bm.verts.new(u(k * 360 / N) * (apo / math.cos(math.pi / N)) + Vector((0, 0, z))) for k in range(N)] for z, apo in prof]
    for j in range(len(R)):                         # side and top bands: two triangles per cell, each its own colour (chopped fruit)
        for k in range(N):
            a, b, c, d = R[j][k], R[j][(k + 1) % N], R[(j + 1) % len(R)][(k + 1) % N], R[(j + 1) % len(R)][k]
            if j >= 6: faces.append(P.face([a, b, c, d], CREAM_D)); continue
            pick = lambda t: MASH_SLOTS[(k * 7 + j * 5 + t * 3 + k // 4) % len(MASH_SLOTS)]
            tris = ((a, b, c), (a, c, d)) if (j + k) % 2 else ((a, b, d), (b, c, d))
            for t, tri in enumerate(tris): faces.append(P.face(list(tri), pick(t)))
    P.comp.append(('heap', faces, False))
    for r, a, z, s, slot, rot, tilt in CHUNKS:
        blob(P, 'chunk', u(a) * r + Vector((0, 0, z + 0.022)), s, s * 0.78, s * 0.62, slot, math.radians(rot), math.radians(tilt), kind='wedge')
    for r, a, slot in TOPPERS:
        blob(P, 'topper', u(a) * r + Vector((0, 0, 1.006)), 0.046, 0.040, MASH_TOP - 1.006, slot, math.radians(a + 25), 0.0, kind='wedge')
    return P

# ---------------- pressing plate and cribbing blocks (move down together) ----------------
def build_plate():
    P = Part('Plate')
    annulus(P, 'disc', PL_Z0, PL_Z1, PL_R, PL_HOLE, N, WOOD_M, top=CREAM_IN, ch=0.012, phase=0.0)
    for y in (-0.105, 0.105):
        beam(P, 'block_x', (-0.200, y, PL_Z1 + 0.0315), (0.200, y, PL_Z1 + 0.0315), 0.074, 0.065, WOOD, cap=CREAM_IN, ch=0.010)
    for x in (-0.095, 0.095):
        beam(P, 'block_y', (x, -0.162, NUT_Z0 - 0.0335), (x, 0.162, NUT_Z0 - 0.0335), 0.074, 0.069, WOOD_M, cap=CREAM_IN, ch=0.010)
    return P

# ---------------- travelling nut with the long T handle ----------------
def build_screw():
    P = Part('Screw')
    annulus(P, 'washer', NUT_Z0, NUT_Z0 + 0.019, 0.134, 0.0535, 8, METAL, top=METAL_L)
    annulus(P, 'nut', NUT_Z0 + 0.018, NUT_Z1, 0.102, 0.0530, 8, RED, ch=0.016)
    for sx in (-1, 1):
        sweep(P, 'bar', (sx * 0.082, 0, BAR_Z), (sx * 0.475, 0, BAR_Z), ngon(0.043, 8, math.pi / 8),
              [(0, 1.12, 0), (0.14, 1.12, 0), (0.24, 0.82, 0), (1, 0.95, 0)], WOOD, WOOD, WOOD, ref=(0, 0, 1))
        rod(P, 'knob', (sx * 0.455, 0, BAR_Z), (sx * 0.540, 0, BAR_Z), 0.060, RED, n=8, ch=0.016)
    return P

# ---------------- juice: pool in the tray, film in the spout, falling stream ----------------
def build_juice():
    P = Part('Juice')
    annulus(P, 'pool', FLOOR - 0.001, FLOOR + 0.013, 0.3915, 0.285, 16, JUICE_D, top=JUICE)
    film = [(-.0385, -.001), (.0385, -.001), (.0385, .014), (-.0385, .014)]
    sweep(P, 'film', (0, -0.388, 0.5164), (0, -0.5815, 0.4781), film, [(0, 1, 0), (1, 1, 0)], JUICE, JUICE_D, JUICE_D, ref=(1, 0, 0))
    path = [(-0.575, 0.4855), (-0.596, 0.474), (-0.608, 0.442), (-0.611, 0.370), (-0.610, 0.293)]
    ps.path_sweep(P, 'stream', [Vector((0, y, z)) for y, z in path], (1, 0, 0),
                  [(-0.006, -0.016), (0.006, -0.016), (0.006, 0.016), (-0.006, 0.016)], JUICE, JUICE)
    return P

# ---------------- jug under the spout, filled with juice ----------------
def build_jug():
    P = Part('Jug')
    c = Vector((JUG[0], JUG[1], 0))
    prof = [(0.0, 0.086), (0.020, 0.100), (0.075, 0.128), (0.140, 0.133), (0.192, 0.126), (0.248, 0.096), (0.280, 0.092),
            (0.338, 0.112), (0.338, 0.096), (0.296, 0.081)]
    revolve(P, 'body', prof, 12, lambda j, k: (CREAM_D, CREAM, CREAM, RED, CREAM, CREAM, CREAM_B, CREAM_B, CREAM_D)[j],
            c=c, cap0=CREAM_D, cap1=JUICE, ground=True)
    pts = [c + Vector((x, 0, z)) for x, z in ((0.095, 0.285), (0.168, 0.283), (0.196, 0.230), (0.185, 0.145), (0.118, 0.115))]
    ps.path_sweep(P, 'handle', pts, (0, 1, 0), [(-0.015, -0.017), (0.015, -0.017), (0.015, 0.017), (-0.015, 0.017)], WOOD, WOOD)
    return P

def build_apples():
    P = Part('Apples')
    apple(P, 'apple_red', (-0.245, -0.560, 0.064 * 0.86), 0.064, RED, ground=True)
    apple(P, 'apple_green', (-0.185, -0.690, 0.054 * 0.86), 0.054, GREEN, ground=True)
    return P

st.add(build_frame())
st.add(build_basket(), (0, 0, FLOOR))
st.add(build_mash(), (0, 0, FLOOR))
st.add(build_plate(), (0, 0, (PL_Z0 + PL_Z1) / 2))
st.add(build_screw(), (0, 0, BAR_Z))
st.add(build_juice(), (0, -0.40, FLOOR))
st.add(build_jug(), (JUG[0], JUG[1], 0))
st.add(build_apples(), (0, -0.58, 0))
# ================================ authored LOD1 (same parts and pivots, ~55 % of the triangles) ================================
# Built from the same dimensions: chamfers, rivets and inner steps are removed, colour borders stay on polygon edges
# (the shared decimation tool turned the red band of the jug into a zig-zag and cut wedges into the staves).
def lod_frame():
    P = Part('Frame')
    revolve(P, 'deck', [(DECK_Z0, 0.419), (DECK_Z1, 0.416)], 16, WOOD_M, cap0=WOOD_M, cap1=WOOD)
    for a in LEG_ANG:
        d = u(a)
        lleg(P, d * 0.475, d * 0.335 + Vector((0, 0, 0.415)), 0.135, 0.112)
        lbeam(P, 'head', d * 0.300 + Vector((0, 0, 0.420)), d * 0.458 + Vector((0, 0, 0.420)), 0.125, 0.105, WOOD)
        lbeam(P, 'redcap', d * 0.452 + Vector((0, 0, 0.420)), d * 0.474 + Vector((0, 0, 0.420)), 0.056, 0.056, RED)
        lbeam(P, 'spoke', Vector((0, 0, 0.150)), d * 0.420 + Vector((0, 0, 0.150)), 0.050, 0.062, WOOD_D)
    revolve(P, 'hub', [(0.100, 0.082), (0.200, 0.082)], 6, WOOD_M, cap0=WOOD_M, cap1=WOOD)
    rod(P, 'pillar', (0, 0, 0.195), (0, 0, 0.386), 0.070, WOOD_D, n=6)
    ps.shell(P, 'tray', [(0.461, 0.394), (0.546, 0.446), (0.574, 0.446), (0.574, 0.408), (FLOOR, 0.388)], 16,
             lambda j, k: (RED, RED, RED, RED_D)[j], RED_D, RED_D, ground=False)
    prof = [(-.056, -.016), (.056, -.016), (.056, .034), (.038, .034), (.038, 0), (-.038, 0), (-.038, .034), (-.056, .034)]
    sweep(P, 'spout', (0, -0.400, 0.514), (0, -0.582, 0.478), prof, [(0, 1, 0), (1, 1, 0)], METAL, METAL_L, METAL_L, ref=(1, 0, 0))
    rod(P, 'shank', (0, 0, 0.470), (0, 0, 1.090), 0.040, METAL_D, n=6)
    z0, z1 = 1.075, SP_TOP; bands = 12                                    # the thread as clean alternating rings
    prof = [(z0 + (z1 - z0) * i / bands, math.cos(math.pi / 6) * (SP_R if i % 2 else SP_r)) for i in range(bands + 1)]
    revolve(P, 'thread', prof, 6, lambda j, k: METAL_D if j % 2 else METAL_L, cap0=METAL, cap1=METAL)
    revolve(P, 'topcap', [(SP_TOP - 0.006, 0.056), (1.602, 0.048)], 6, METAL, cap0=METAL, cap1=METAL_L)
    return P

def lod_basket():
    P = Part('Basket')
    for k in range(N):
        a = (k + 0.5) * 360 / N; d = u(a); t = Vector((-d.y, d.x, 0)); w = STAVE_W / 2
        prof = [(BK_RI, -w), (BK_RO - 0.003, -w), (BK_RO - 0.003, w), (BK_RI, w)]
        P.loft('stave', [[d * r + t * q + Vector((0, 0, z)) for r, q in prof] for z in (FLOOR - 0.001, BK_Z1)],
               lambda j, kk: (WOOD_M, WOOD, WOOD_M, WOOD_D)[kk], WOOD_D, CREAM_IN)
    for z0, z1 in HOOPS:                                                  # triangular section: same outer band, one loop less
        revolve(P, 'hoop', [((z0 + z1) / 2, 0.296), (z0, 0.313), (z1, 0.313)], N, METAL_D, closed=True, phase=0.0)
    for k in (8, 15):
        d = u((k + 0.5) * 360 / N)
        lbeam(P, 'latch', d * 0.309 + Vector((0, 0, 0.545)), d * 0.309 + Vector((0, 0, 0.932)), 0.040, 0.022, METAL, ref=(-d.y, d.x, 0))
    return P

LOD_CHUNKS = (0, 1, 3, 4, 5, 7, 9, 11, 15)                                 # indices into CHUNKS (the others sit deep at the back)

def lod_mash():
    P = Part('Mash')
    prof = [(FLOOR - 0.0015, 0.262), (0.760, 0.262), (0.895, 0.262), (0.950, 0.215), (0.992, 0.130), (0.982, 0.061), (FLOOR - 0.0015, 0.061)]
    bm = P.bm; faces = []
    R = [[bm.verts.new(u(k * 360 / N) * (apo / math.cos(math.pi / N)) + Vector((0, 0, z))) for k in range(N)] for z, apo in prof]
    for j in range(len(R)):
        for k in range(N):
            a, b, c, d = R[j][k], R[j][(k + 1) % N], R[(j + 1) % len(R)][(k + 1) % N], R[(j + 1) % len(R)][k]
            if j >= 5: faces.append(P.face([a, b, c, d], CREAM_D)); continue
            j0 = j + 1                                                     # same colour pattern as the matching LOD0 band
            pick = lambda t: MASH_SLOTS[(k * 7 + j0 * 5 + t * 3 + k // 4) % len(MASH_SLOTS)]
            tris = ((a, b, c), (a, c, d)) if (j0 + k) % 2 else ((a, b, d), (b, c, d))
            for t, tri in enumerate(tris): faces.append(P.face(list(tri), pick(t)))
    P.comp.append(('heap', faces, False))
    for i in LOD_CHUNKS:
        r, a, z, size, slot, rot, tilt = CHUNKS[i]
        blob(P, 'chunk', u(a) * r + Vector((0, 0, z + 0.022)), size, size * 0.78, size * 0.62, slot, math.radians(rot), math.radians(tilt), n=4)
    for r, a, slot in TOPPERS:
        blob(P, 'topper', u(a) * r + Vector((0, 0, 1.006)), 0.046, 0.040, MASH_TOP - 1.006, slot, math.radians(a + 25), 0.0, n=4)
    return P

def lod_plate():
    P = Part('Plate')
    annulus(P, 'disc', PL_Z0, PL_Z1, PL_R, PL_HOLE, N, WOOD_M, top=CREAM_IN, phase=0.0)
    for y in (-0.105, 0.105):
        lbeam(P, 'block_x', (-0.200, y, PL_Z1 + 0.0315), (0.200, y, PL_Z1 + 0.0315), 0.074, 0.065, WOOD, cap=CREAM_IN)
    for x in (-0.095, 0.095):
        lbeam(P, 'block_y', (x, -0.162, NUT_Z0 - 0.0335), (x, 0.162, NUT_Z0 - 0.0335), 0.074, 0.069, WOOD_M, cap=CREAM_IN)
    return P

def lod_screw():
    P = Part('Screw')
    annulus(P, 'washer', NUT_Z0, NUT_Z0 + 0.019, 0.134, 0.0535, 8, METAL, top=METAL_L)
    annulus(P, 'nut', NUT_Z0 + 0.018, NUT_Z1, 0.100, 0.0530, 8, RED)
    for sx in (-1, 1):
        sweep(P, 'bar', (sx * 0.082, 0, BAR_Z), (sx * 0.475, 0, BAR_Z), ngon(0.043, 6, 0.0), [(0, 1.08, 0), (1, 0.95, 0)],
              WOOD, WOOD, WOOD, ref=(0, 0, 1))
        rod(P, 'knob', (sx * 0.455, 0, BAR_Z), (sx * 0.540, 0, BAR_Z), 0.058, RED, n=8)
    return P

def lod_juice():
    P = Part('Juice')
    revolve(P, 'pool', [(FLOOR - 0.001, 0.388), (FLOOR + 0.013, 0.3915), (FLOOR + 0.013, 0.285)], 16,
            lambda j, k: (JUICE_D, JUICE, JUICE_D)[j], closed=True)
    film = [(-.0385, -.001), (.0385, -.001), (.0385, .014), (-.0385, .014)]
    sweep(P, 'film', (0, -0.388, 0.5164), (0, -0.5815, 0.4781), film, [(0, 1, 0), (1, 1, 0)], JUICE, JUICE_D, JUICE_D, ref=(1, 0, 0))
    path = [(-0.575, 0.4855), (-0.606, 0.452), (-0.610, 0.293)]
    ps.path_sweep(P, 'stream', [Vector((0, y, z)) for y, z in path], (1, 0, 0),
                  [(-0.006, -0.016), (0.006, -0.016), (0.006, 0.016), (-0.006, 0.016)], JUICE, JUICE)
    return P

def lod_jug():
    P = Part('Jug')
    c = Vector((JUG[0], JUG[1], 0))
    # the red band is one whole ring of facets between z 0.140 and 0.192, exactly as in LOD0
    prof = [(0.0, 0.088), (0.075, 0.129), (0.140, 0.133), (0.192, 0.126), (0.280, 0.092), (0.338, 0.112), (0.338, 0.096), (0.296, 0.081)]
    revolve(P, 'body', prof, 12, lambda j, k: (CREAM_D, CREAM, RED, CREAM, CREAM_B, CREAM_B, CREAM_D)[j], c=c, cap0=CREAM_D, cap1=JUICE, ground=True)
    pts = [c + Vector((x, 0, z)) for x, z in ((0.095, 0.285), (0.192, 0.255), (0.186, 0.145), (0.118, 0.115))]
    ps.path_sweep(P, 'handle', pts, (0, 1, 0), [(-0.015, -0.017), (0.015, -0.017), (0.015, 0.017), (-0.015, 0.017)], WOOD, WOOD)
    return P

def lod_apples():
    P = Part('Apples')
    for name, (x, y), r, slot in (('apple_red', (-0.245, -0.560), 0.064, RED), ('apple_green', (-0.185, -0.690), 0.054, GREEN)):
        c = Vector((x, y, r * 0.86))
        prof = [(-r * 0.86, r * .43), (-r * .61, r * .78), (r * .05, r * .93), (r * .52, r * .78), (r * .74, r * .28),
                (r * .72, r * .10), (r * 1.20, r * .09)]
        revolve(P, name, prof, 6, lambda j, k: WOOD_DD if j >= 5 else slot, c=c, cap0=slot, cap1=WOOD_DD, ground=True)
    return P

for _P in (lod_frame(), lod_basket(), lod_mash(), lod_plate(), lod_screw(), lod_juice(), lod_jug(), lod_apples()):
    st.add_lod1(_P)
st.build((2200, 4000))
st.connectivity()
st.coplanar()

def mash_scale(d):
    return min(1.0, (PL_Z0 - d - (FLOOR - 0.0015)) / (MASH_TOP - (FLOOR - 0.0015)))

def pose(d, turn=None):
    turn = -2 * math.pi * d / PITCH if turn is None else turn            # right-hand thread: clockwise (from top) = down
    zb = FLOOR - 0.0015
    return {'Plate': Matrix.Translation((0, 0, -d)),
            'Screw': Matrix.Translation((0, 0, -d)) @ Matrix.Rotation(turn, 4, 'Z'),
            'Mash': Matrix.Translation((0, 0, zb)) @ Matrix.Diagonal((1, 1, mash_scale(d), 1)) @ Matrix.Translation((0, 0, -zb))}
allowed = {('Mash.heap', 'Frame.tray'), ('Mash.heap', 'Juice.pool'), ('Screw.washer', 'Plate.block_y'), ('Mash.topper', 'Plate.disc')}
poses = [(f'd {d:.3f}', pose(d)) for d in (0, 0.02, 0.04, 0.08, 0.12, 0.16, 0.20, TRAVEL)]
poses += [(f'd {d:.3f} handle at {deg} deg', pose(d, math.radians(deg))) for d in (0, TRAVEL) for deg in (30, 45, 90, 135)]
st.motion('press', poses, allowed)
for d in (0, 0.04, 0.12, TRAVEL):
    print(f'KINEMATICS d {d:.3f}: plate bottom {PL_Z0 - d:.3f} mash scaleZ {mash_scale(d):.4f} nut bottom {NUT_Z0 - d:.3f} '
          f'basket rim {BK_Z1} turns {d / PITCH:.2f}')

PREVIEW = dict(view=(-0.36, -1.0, 0.42), fill_h=0.88, fill_w=0.80)
if 'check' in sys.argv:
    out = os.path.join(tempfile.gettempdir(), 'FarmProcessing_check', 'STA05'); os.makedirs(out, exist_ok=True)
    print('ERRORS', st.errors)
    station_render.preview(list(st.obs.values()), os.path.join(out, 'draft.png'), **PREVIEW)
    print('draft', out)
else:
    st.finish(PREVIEW)
