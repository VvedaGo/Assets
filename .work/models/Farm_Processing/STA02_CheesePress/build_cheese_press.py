# STA-02 Lever cheese press (dead-weight) -> FMS_Workshop_STA_02. Redesign 2026-12-03.
# Headless: blender --background --factory-startup --python build_cheese_press.py [-- check]
#   no args  : build + checks + motion checks + FBX + .fbm + library .blend + preview
#   -- check : build + checks + draft render to %TEMP% only (nothing written to art/ except the atlas PNG)
# Then rebuild LOD1:  ... --python Tools/blender/make_lod1.py -- --art <repo>/art/Farm_Processing FMS_Workshop_STA_02
import bpy, math, os, sys, tempfile
from pathlib import Path
from mathutils import Vector, Matrix
sys.dont_write_bytecode = True                 # no __pycache__ in _common / Tools
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_common'))
import station_kit as kit
import station_render
from station_kit import *
import pack_shapes as ps

NAME = 'FMS_Workshop_STA_02'
# 13 cheese, 14 cheese rind, 15 stone
st = kit.Station(NAME, 'STA02', ('#F4C95A', '#DFA93A', '#A7A39A'), Path(__file__).resolve().parent)
CHEESE, CHEESE_D, STONE = X13, X14, X15

# ---------------- dimensions (m), front = -Y ----------------
PIV = Vector((-0.35, 0.0, 1.06))        # lever fulcrum pin (axis Y)
LEV_H, LEV_W = 0.076, 0.08              # lever height / depth
LEV_X0, LEV_X1 = -0.455, 0.50
HANG = 0.81                             # fulcrum -> weight pin
MX = -0.07                              # mould axis x
ARM = MX - PIV.x                        # fulcrum -> follower
SAD_R = 0.030                           # follower saddle radius
CH_Z0, CH_Z1 = 0.5595, 0.862            # cheese head
TH_MIN, TH_MAX = -7.0, 20.0             # lever angle, deg, positive = weight end up
zf = lambda y: 0.464 + (y + 0.315) * 0.12     # sloped drain-tray floor

def plate_dz(th):
    t = math.radians(th); return ARM * math.tan(t) - (LEV_H / 2 + SAD_R) * (1 / math.cos(t) - 1)

# ---------------- sloped drain tray and the level pedestal under the mould (LOD0 and LOD1) ----------------
def tray_and_pedestal(P):
    # sloped drain tray: floor falls towards the front (-Y) and narrows into the spout
    outer = [(-.045, -.315), (-.045, -.225), (-.19, -.150), (-.19, .19), (.19, .19), (.19, -.150), (.045, -.225), (.045, -.315)]
    inner = [(-.028, -.315), (-.028, -.214), (-.172, -.139), (-.172, .172), (.172, .172), (.172, -.139), (.028, -.214), (.028, -.315)]
    bm = P.bm
    Ob = [bm.verts.new((MX + x, y, 0.449)) for x, y in outer]; Ot = [bm.verts.new((MX + x, y, zf(y) + 0.036)) for x, y in outer]
    It = [bm.verts.new((MX + x, y, zf(y) + 0.036)) for x, y in inner]; If = [bm.verts.new((MX + x, y, zf(y))) for x, y in inner]
    fs = []
    for i in range(7):
        fs.append(P.face([Ob[i], Ob[i + 1], Ot[i + 1], Ot[i]], WOOD_M))
        fs.append(P.face([Ot[i], Ot[i + 1], It[i + 1], It[i]], WOOD))
        fs.append(P.face([It[i], It[i + 1], If[i + 1], If[i]], WOOD_M))
    fs.append(P.face(list(If), WOOD_D)); fs.append(P.face(list(reversed(Ob)), WOOD_M))
    fs.append(P.face([Ob[0], Ot[0], It[0], If[0]], WOOD)); fs.append(P.face([Ob[7], If[7], It[7], Ot[7]], WOOD))
    fs.append(P.face([Ob[0], If[0], If[7], Ob[7]], WOOD))
    P.comp.append(('tray', fs, False))
    # level pedestal under the mould (bottom follows the sloped floor)
    prof = [(MX + x, y) for x, y in ngon(0.147, 12, math.pi / 12)]
    P.loft('pedestal', [[Vector((x, y, zf(y) - 0.001)) for x, y in prof], [Vector((x, y, 0.546)) for x, y in prof]], WOOD, WOOD_D, WOOD)

# ---------------- frame: bench, drain tray, fulcrum ----------------
def build_frame():
    P = Part('Frame')
    rect_prism(P, 'top', -0.12, 0, 0.72, 0.44, 0.03, [(0.38, 0.007), (0.387, 0), (0.438, 0), (0.45, 0.012)], WOOD, WOOD, WOOD)
    for sx, fx, tx in ((-1, -0.425, -0.405), (1, 0.185, 0.165)):
        for sy in (-1, 1):
            leg(P, (fx, sy * 0.185, 0), (tx, sy * 0.155, 0.41), 0.10, 0.085)
    for sy in (-1, 1):
        beam(P, 'rail_x', (-0.419, sy * 0.176, 0.12), (0.179, sy * 0.176, 0.12), 0.045, 0.05, WOOD_D)
    for x in (-0.419, 0.179):
        beam(P, 'rail_y', (x, -0.176, 0.125), (x, 0.176, 0.125), 0.045, 0.05, WOOD_D)
    for y0, y1 in ((-0.150, -0.054), (-0.048, 0.048), (0.054, 0.150)):                      # lower shelf planks
        slab(P, 'shelf', -0.43, 0.19, y0, y1, 0.149, 0.17, WOOD_M, WOOD, ch=0.006)
    for x in (-0.43, 0.19):
        sweep(P, 'redcap', (x, -0.216, 0.415), (x, -0.233, 0.415), chamf_rect(0.052, 0.052, 0.007),
              [(0, 1, 0), (0.6, 1, 0), (1, 1, 0.004)], RED, RED, RED, ref=(0, 0, 1))
    # fulcrum: two cheek posts, spacer, outer braces, pin with hex heads
    for sy in (-1, 1):
        box(P, 'cheek', -0.395, -0.305, sy * 0.048 - (0.048 if sy < 0 else 0), sy * 0.048 + (0.048 if sy > 0 else 0), 0.44, 1.18, WOOD, ch=0.012)
        beam(P, 'brace', (-0.452, sy * 0.072, 0.445), (-0.384, sy * 0.072, 0.72), 0.040, 0.050, WOOD_M)
        rod(P, 'pinhead', (PIV.x, sy * 0.094, PIV.z), (PIV.x, sy * 0.122, PIV.z), 0.032, METAL, METAL_L, n=6)
    box(P, 'spacer', -0.392, -0.308, -0.052, 0.052, 0.449, 0.62, WOOD_M)
    slab(P, 'spacer_cap', -0.400, -0.300, -0.056, 0.056, 0.60, 0.635, METAL_D, ch=0.006)
    rod(P, 'pin', (PIV.x, -0.10, PIV.z), (PIV.x, 0.10, PIV.z), 0.018, METAL_D, n=8)
    tray_and_pedestal(P)
    # lower shelf: spare red-wax cheese wheel and a spare iron weight
    revolve(P, 'wheel', [(0.168, 0.082), (0.186, 0.096), (0.246, 0.096), (0.264, 0.082)], 14,
            lambda j, k: RED if j != 0 else RED_D, c=(-0.235, 0.015, 0), cap0=RED_D, cap1=RED)
    revolve(P, 'spare_weight', [(0.168, 0.052), (0.18, 0.062), (0.238, 0.062), (0.255, 0.046)], 8, METAL_D,
            c=(0.055, 0.0, 0), cap0=METAL_D, cap1=METAL)
    rod(P, 'spare_knob', (0.055, 0, 0.252), (0.055, 0, 0.292), 0.018, METAL, n=8, r1=0.024, ch=0.005)
    return P

# ---------------- perforated tin mould ----------------
def build_mould():
    P = Part('Mould')
    prof = [(0.545, .159), (0.575, .159), (0.579, .153), (0.628, .153), (0.688, .153), (0.746, .153),
            (0.752, .160), (0.778, .160), (0.778, .140), (0.560, .140)]
    odd = {k for k in range(14) if k % 2}; even = {k for k in range(14) if not k % 2}
    # blind recesses with a cheese-coloured bottom: the curd shows through the perforation
    holes = {2: (0.0175, odd, 0.012, CHEESE_D), 3: (0.0175, even, 0.012, CHEESE_D), 4: (0.0175, odd, 0.012, CHEESE_D)}
    start = len(P.bm.verts)
    ps.shell(P, 'mould', prof, 14, lambda j, k: (METAL, METAL, METAL_L, METAL_L, METAL_L, METAL, METAL, METAL_L, METAL_D)[j],
             METAL_D, METAL_D, holes=holes, hole_slot=METAL_D, hn=5, ground=False)
    P.bm.verts.ensure_lookup_table()
    for v in list(P.bm.verts)[start:]: v.co.x += MX
    return P

def build_cheese():
    P = Part('Cheese')
    revolve(P, 'cheese', [(CH_Z0, 0.134), (0.836, 0.134), (0.852, 0.125), (CH_Z1, 0.106)], 14,
            lambda j, k: CHEESE if j == 0 else (CHEESE_D if j == 1 else CHEESE), c=(MX, 0, 0), cap0=CHEESE_D, cap1=CHEESE)
    return P

# ---------------- follower: pressing disc + stem + saddle ----------------
def build_plate():
    P = Part('Plate')
    revolve(P, 'disc', [(0.8615, 0.122), (0.868, 0.129), (0.897, 0.129), (0.905, 0.120)], 14, WOOD, c=(MX, 0, 0), cap0=WOOD_M, cap1=CREAM_IN)
    box(P, 'batten', MX - 0.095, MX + 0.095, -0.030, 0.030, 0.903, 0.926, WOOD_M, WOOD, ch=0.007)
    rod(P, 'stem', (MX, 0, 0.922), (MX, 0, 0.978), 0.027, WOOD_D, n=8)
    za = PIV.z - LEV_H / 2 - SAD_R
    arc_ = [(MX + SAD_R * math.cos(math.pi * i / 6), za + SAD_R * math.sin(math.pi * i / 6)) for i in range(7)]
    extrude(P, 'saddle', [(MX + SAD_R, za - 0.022)] + arc_ + [(MX - SAD_R, za - 0.022)], -0.036, 0.036, METAL, METAL_L)
    return P

# ---------------- lever ----------------
def build_lever():
    P = Part('Lever')
    z0, z1 = PIV.z - LEV_H / 2, PIV.z + LEV_H / 2
    box(P, 'beam', LEV_X0, LEV_X1, -LEV_W / 2, LEV_W / 2, z0, z1, WOOD_M, WOOD, ch=0.010)
    for x in (-0.432, 0.215):
        slab(P, 'band', x - 0.016, x + 0.016, -0.0455, 0.0455, z0 - 0.0055, z1 + 0.0055, METAL_D, ch=0.006)
    for x in (0.285, 0.33, 0.375):                                    # notches for other weight positions
        slab(P, 'notch', x - 0.008, x + 0.008, -0.030, 0.030, z1 - 0.002, z1 + 0.018, METAL, METAL_L)
    rod(P, 'hang_pin', (PIV.x + HANG, -0.065, PIV.z), (PIV.x + HANG, 0.065, PIV.z), 0.012, METAL, METAL_L, n=8)
    rod(P, 'grip', (0.494, 0, PIV.z), (0.549, 0, PIV.z), 0.050, RED, n=8, ch=0.012)
    return P

# ---------------- hanging stone weight ----------------
def build_weight():
    P = Part('Weight')
    hx = PIV.x + HANG
    for sy in (-1, 1):
        slab(P, 'strap', hx - 0.017, hx + 0.017, min(sy * 0.047, sy * 0.060), max(sy * 0.047, sy * 0.060), 0.950, 1.088, METAL_D)
    slab(P, 'yoke', hx - 0.019, hx + 0.019, -0.063, 0.063, 0.938, 0.962, METAL_D)
    rod(P, 'hook', (hx, 0, 0.892), (hx, 0, 0.944), 0.013, METAL, n=6)
    ring = [Vector((hx + 0.030 * math.cos(2 * math.pi * i / 8), 0, 0.872 + 0.030 * math.sin(2 * math.pi * i / 8))) for i in range(8)]
    ps.path_sweep(P, 'eye', ring, (0, 1, 0), [(-0.007, -0.007), (0.007, -0.007), (0.007, 0.007), (-0.007, 0.007)], METAL, METAL, closed=True)
    rect_prism(P, 'stone', hx, 0, 0.172, 0.172, 0.040, [(0.595, 0.022), (0.625, 0.0), (0.800, 0.008), (0.850, 0.040)], STONE, STONE, STONE)
    rect_prism(P, 'iron_band', hx, 0, 0.178, 0.178, 0.042, [(0.682, 0.004), (0.688, 0.0), (0.722, 0.0), (0.728, 0.004)], METAL_D, METAL_D, METAL_D)
    return P

# ---------------- whey: film in the tray and the drip into the pail ----------------
def build_whey():
    P = Part('Whey')
    plan = [(-.021, -.316), (.021, -.316), (.021, -.232), (.100, -.165), (.112, -.095), (-.112, -.095), (-.100, -.165), (-.021, -.232)]
    P.loft('film', [[Vector((MX + x, y, zf(y) - 0.001)) for x, y in plan], [Vector((MX + x, y, zf(y) + 0.007)) for x, y in plan]],
           CREAM, CREAM, CREAM)
    path = [(-0.309, 0.468), (-0.327, 0.462), (-0.343, 0.435), (-0.349, 0.37), (-0.351, 0.183)]
    ps.path_sweep(P, 'stream', [Vector((MX, y, z)) for y, z in path], (1, 0, 0),
                  [(-0.0035, -0.0075), (0.0035, -0.0075), (0.0035, 0.0075), (-0.0035, 0.0075)], CREAM, CREAM)
    return P

def build_pail():
    P = Part('Pail')
    c = (MX, -0.368, 0)
    a = lambda z: 0.094 + 0.020 * z / 0.22
    revolve(P, 'staves', [(0.0, 0.088), (0.012, a(0.012)), (0.22, a(0.22)), (0.22, 0.097), (0.185, 0.095)], 10,
            lambda j, k: (WOOD if k % 2 else WOOD_M) if j < 2 else (WOOD if j == 2 else WOOD_D), c=c, cap0=WOOD_D, cap1=CREAM_B, ground=True)
    for z0, z1 in ((0.035, 0.062), (0.158, 0.185)):
        revolve(P, 'hoop', [(z0, a(z0) - 0.004), (z0, a(z0) + 0.007), (z1, a(z1) + 0.007), (z1, a(z1) - 0.004)], 10, METAL_D, c=c, closed=True)
    return P

st.add(build_frame())
st.add(build_mould(), (MX, 0, 0.545))
st.add(build_cheese(), (MX, 0, CH_Z0))
st.add(build_plate(), (MX, 0, CH_Z1))
st.add(build_lever(), PIV)
st.add(build_weight(), (PIV.x + HANG, 0, PIV.z))
st.add(build_whey(), (MX, -0.315, zf(-0.315)))
st.add(build_pail(), (MX, -0.368, 0))
# ================================ authored LOD1 (same parts and pivots, ~55 % of the triangles) ================================
# Built from the same dimensions: chamfers, bolts and inner detail are removed, colour borders stay on polygon edges
# (the shared decimation tool broke the perforated mould wall and the pail hoops into random triangles).
def lod_frame():
    P = Part('Frame')
    rect_prism(P, 'top', -0.12, 0, 0.72, 0.44, 0.03, [(0.38, 0), (0.438, 0), (0.45, 0.012)], WOOD, WOOD, WOOD)
    for fx, tx in ((-0.425, -0.405), (0.185, 0.165)):
        for sy in (-1, 1):
            lleg(P, (fx, sy * 0.185, 0), (tx, sy * 0.155, 0.41), 0.10, 0.085)
    for sy in (-1, 1):
        lbeam(P, 'rail_x', (-0.419, sy * 0.176, 0.12), (0.179, sy * 0.176, 0.12), 0.045, 0.05, WOOD_D)
    for x in (-0.419, 0.179):
        lbeam(P, 'rail_y', (x, -0.176, 0.125), (x, 0.176, 0.125), 0.045, 0.05, WOOD_D)
    for y0, y1 in ((-0.150, -0.054), (-0.048, 0.048), (0.054, 0.150)):
        slab(P, 'shelf', -0.43, 0.19, y0, y1, 0.149, 0.17, WOOD_M, WOOD)
    for x in (-0.43, 0.19):
        lbeam(P, 'redcap', (x, -0.216, 0.415), (x, -0.233, 0.415), 0.05, 0.05, RED)
    for sy in (-1, 1):
        slab(P, 'cheek', -0.395, -0.305, sy * 0.048 - (0.048 if sy < 0 else 0), sy * 0.048 + (0.048 if sy > 0 else 0), 0.44, 1.18, WOOD)
        lbeam(P, 'brace', (-0.452, sy * 0.072, 0.445), (-0.384, sy * 0.072, 0.72), 0.040, 0.050, WOOD_M)
        rod(P, 'pinhead', (PIV.x, sy * 0.094, PIV.z), (PIV.x, sy * 0.122, PIV.z), 0.032, METAL, METAL_L, n=6)
    slab(P, 'spacer', -0.392, -0.308, -0.052, 0.052, 0.449, 0.62, WOOD_M)
    slab(P, 'spacer_cap', -0.400, -0.300, -0.056, 0.056, 0.60, 0.635, METAL_D)
    rod(P, 'pin', (PIV.x, -0.10, PIV.z), (PIV.x, 0.10, PIV.z), 0.018, METAL_D, n=6)
    tray_and_pedestal(P)
    revolve(P, 'wheel', [(0.168, 0.093), (0.264, 0.093)], 8, RED, c=(-0.235, 0.015, 0), cap0=RED_D, cap1=RED)
    revolve(P, 'spare_weight', [(0.168, 0.062), (0.262, 0.048)], 6, METAL_D, c=(0.055, 0.0, 0), cap0=METAL_D, cap1=METAL)
    return P

def lod_mould():
    P = Part('Mould')
    # (z, apothem) of LOD0; bands 1..3 carry the perforations, here as flat cheese-coloured diamonds in the facet plane
    prof = [(0.545, .159), (0.579, .153), (0.628, .153), (0.688, .153), (0.746, .153), (0.752, .160), (0.778, .160),
            (0.778, .140), (0.560, .140)]
    cols = (METAL, METAL_L, METAL_L, METAL_L, METAL, METAL, METAL_L, METAL_D)
    R = [[P.bm.verts.new(v + Vector((MX, 0, 0))) for v in ps.ringco(z, a, 14)] for z, a in prof]; faces = []
    for j in range(len(R) - 1):
        for k in range(14):
            A, B, C, D = R[j][k], R[j][(k + 1) % 14], R[j + 1][(k + 1) % 14], R[j + 1][k]
            if j in (1, 2, 3) and k % 2 == (0 if j != 2 else 1):
                c = (A.co + B.co + C.co + D.co) / 4; u_ = (B.co - A.co).normalized()
                w = (C.co + D.co) / 2 - (A.co + B.co) / 2; w = (w - u_ * w.dot(u_)).normalized()
                b, r, t, l = [P.bm.verts.new(c + q * 0.019) for q in (-w, u_, w, -u_)]
                for tri in ((A, B, b), (B, r, b), (B, C, r), (C, t, r), (C, D, t), (D, l, t), (D, A, l), (A, b, l)):
                    faces.append(P.face(list(tri), cols[j]))
                faces.append(P.face([b, r, t, l], CHEESE_D))
            else:
                faces.append(P.face([A, B, C, D], cols[j]))
    faces.append(P.face(list(reversed(R[0])), METAL_D)); faces.append(P.face(list(R[-1]), METAL_D))
    P.comp.append(('mould', faces, False))
    return P

def lod_cheese():
    P = Part('Cheese')
    revolve(P, 'cheese', [(CH_Z0, 0.134), (0.838, 0.134), (CH_Z1, 0.108)], 14,
            lambda j, k: CHEESE if j == 0 else CHEESE_D, c=(MX, 0, 0), cap0=CHEESE_D, cap1=CHEESE)
    return P

def lod_plate():
    P = Part('Plate')
    revolve(P, 'disc', [(0.8615, 0.128), (0.905, 0.126)], 14, WOOD, c=(MX, 0, 0), cap0=WOOD_M, cap1=CREAM_IN)
    slab(P, 'batten', MX - 0.095, MX + 0.095, -0.030, 0.030, 0.903, 0.926, WOOD_M, WOOD)
    rod(P, 'stem', (MX, 0, 0.922), (MX, 0, 0.978), 0.027, WOOD_D, n=6)
    za = PIV.z - LEV_H / 2 - SAD_R
    arc_ = [(MX + SAD_R * math.cos(math.pi * i / 4), za + SAD_R * math.sin(math.pi * i / 4)) for i in range(5)]
    extrude(P, 'saddle', [(MX + SAD_R, za - 0.022)] + arc_ + [(MX - SAD_R, za - 0.022)], -0.036, 0.036, METAL, METAL_L)
    return P

def lod_lever():
    P = Part('Lever')
    z0, z1 = PIV.z - LEV_H / 2, PIV.z + LEV_H / 2
    slab(P, 'beam', LEV_X0, LEV_X1, -LEV_W / 2, LEV_W / 2, z0, z1, WOOD_M, WOOD)
    for x in (-0.432, 0.215):
        slab(P, 'band', x - 0.016, x + 0.016, -0.0455, 0.0455, z0 - 0.0055, z1 + 0.0055, METAL_D)
    for x in (0.285, 0.33, 0.375):
        slab(P, 'notch', x - 0.008, x + 0.008, -0.030, 0.030, z1 - 0.002, z1 + 0.018, METAL, METAL_L)
    rod(P, 'hang_pin', (PIV.x + HANG, -0.065, PIV.z), (PIV.x + HANG, 0.065, PIV.z), 0.012, METAL, METAL_L, n=6)
    rod(P, 'grip', (0.494, 0, PIV.z), (0.549, 0, PIV.z), 0.050, RED, n=8)
    return P

def lod_weight():
    P = Part('Weight')
    hx = PIV.x + HANG
    for sy in (-1, 1):
        slab(P, 'strap', hx - 0.017, hx + 0.017, min(sy * 0.047, sy * 0.060), max(sy * 0.047, sy * 0.060), 0.950, 1.088, METAL_D)
    slab(P, 'yoke', hx - 0.019, hx + 0.019, -0.063, 0.063, 0.938, 0.962, METAL_D)
    rod(P, 'hook', (hx, 0, 0.892), (hx, 0, 0.944), 0.013, METAL, n=6)
    ring = [Vector((hx + 0.031 * math.cos(2 * math.pi * i / 6 + math.pi / 2), 0, 0.872 + 0.031 * math.sin(2 * math.pi * i / 6 + math.pi / 2)))
            for i in range(6)]
    ps.path_sweep(P, 'eye', ring, (0, 1, 0), [(-0.007, -0.007), (0.007, -0.007), (0.007, 0.007), (-0.007, 0.007)], METAL, METAL, closed=True)
    rect_prism(P, 'stone', hx, 0, 0.172, 0.172, 0.040, [(0.595, 0.022), (0.625, 0.0), (0.800, 0.008), (0.850, 0.040)], STONE, STONE, STONE)
    rect_prism(P, 'iron_band', hx, 0, 0.178, 0.178, 0.042, [(0.682, 0.0), (0.728, 0.0)], METAL_D, METAL_D, METAL_D)
    return P

def lod_whey():
    P = Part('Whey')
    plan = [(-.021, -.316), (.021, -.316), (.021, -.232), (.100, -.165), (.112, -.095), (-.112, -.095), (-.100, -.165), (-.021, -.232)]
    P.loft('film', [[Vector((MX + x, y, zf(y) - 0.001)) for x, y in plan], [Vector((MX + x, y, zf(y) + 0.007)) for x, y in plan]],
           CREAM, CREAM, CREAM)
    path = [(-0.309, 0.468), (-0.335, 0.452), (-0.349, 0.38), (-0.351, 0.183)]
    ps.path_sweep(P, 'stream', [Vector((MX, y, z)) for y, z in path], (1, 0, 0),
                  [(-0.0035, -0.0075), (0.0035, -0.0075), (0.0035, 0.0075), (-0.0035, 0.0075)], CREAM, CREAM)
    return P

def lod_pail():
    P = Part('Pail')
    c = (MX, -0.368, 0)
    a = lambda z: 0.094 + 0.020 * z / 0.22
    # the two hoops are whole colour bands of the wall: straight borders at any distance
    zs = [(0.0, 0.092), (0.035, a(0.035)), (0.062, a(0.062)), (0.158, a(0.158)), (0.185, a(0.185)), (0.22, a(0.22)), (0.22, 0.097), (0.185, 0.095)]
    revolve(P, 'staves', zs, 10,
            lambda j, k: (METAL_D if j in (1, 3) else (WOOD if k % 2 else WOOD_M)) if j < 5 else (WOOD if j == 5 else WOOD_D),
            c=c, cap0=WOOD_D, cap1=CREAM_B, ground=True)
    return P

for _P in (lod_frame(), lod_mould(), lod_cheese(), lod_plate(), lod_lever(), lod_weight(), lod_whey(), lod_pail()):
    st.add_lod1(_P)
st.build((1600, 3000))
st.connectivity()
st.coplanar()

def pose(th):
    t = math.radians(th); dz = plate_dz(th)
    H = CH_Z1 - CH_Z0; s = min(1.0, (H + dz) / H)
    return {'Lever': Matrix.Translation(PIV) @ Matrix.Rotation(-t, 4, 'Y') @ Matrix.Translation(-PIV),
            'Plate': Matrix.Translation((0, 0, dz)),
            'Weight': Matrix.Translation((HANG * (math.cos(t) - 1), 0, HANG * math.sin(t))),
            'Cheese': Matrix.Translation((MX, 0, CH_Z0)) @ Matrix.Diagonal((1, 1, s, 1)) @ Matrix.Translation((-MX, 0, -CH_Z0))}
allowed = {('Lever.beam', 'Frame.pin'), ('Lever.beam', 'Plate.saddle'), ('Weight.strap', 'Lever.hang_pin'),
           ('Cheese.cheese', 'Plate.disc'), ('Cheese.cheese', 'Mould.mould')}
st.motion('lever', [(f'{th:+.0f} deg', pose(th)) for th in (TH_MIN, -5, -3, 0, 4, 8, 12, 16, TH_MAX)], allowed)
for th in (TH_MIN, 0, TH_MAX):
    t = math.radians(th); dz = plate_dz(th)
    print(f'KINEMATICS th {th:+.0f}: plate dz {dz:+.4f} cheese scaleZ {min(1, (CH_Z1 - CH_Z0 + dz) / (CH_Z1 - CH_Z0)):.4f} '
          f'weight pin ({PIV.x + HANG * math.cos(t):.4f}, 0, {PIV.z + HANG * math.sin(t):.4f})')

PREVIEW = dict(view=(-0.30, -1.0, 0.40), fill_h=0.86, fill_w=0.74)
if 'check' in sys.argv:
    out = os.path.join(tempfile.gettempdir(), 'FarmProcessing_check', 'STA02'); os.makedirs(out, exist_ok=True)
    print('ERRORS', st.errors)
    station_render.preview(list(st.obs.values()), os.path.join(out, 'draft.png'), **PREVIEW)
    print('draft', out)
else:
    st.finish(PREVIEW)
