# STA-10 Horizontal seed-oil screw press -> FMS_Workshop_STA_10. Redesign 2026-12-03.
# Headless: blender --background --factory-startup --python build_oil_press.py [-- check]
#   no args  : build + checks + motion checks + FBX + .fbm + library .blend + preview
#   -- check : build + checks + draft render to %TEMP% only
# Then rebuild LOD1:  ... --python Tools/blender/make_lod1.py -- --art <repo>/art/Farm_Processing FMS_Workshop_STA_10
import bpy, math, os, sys, tempfile
from pathlib import Path
from mathutils import Vector, Matrix
sys.dont_write_bytecode = True                 # no __pycache__ in _common / Tools
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_common'))
import station_kit as kit
import station_render
from station_kit import *
import pack_shapes as ps

NAME = 'FMS_Workshop_STA_10'
# 13 oil, 14 bottle glass, 15 seed cake
st = kit.Station(NAME, 'STA10', ('#E3B01E', '#BCD5CB', '#A28C3C'), Path(__file__).resolve().parent)
OIL, GLASS, CAKE = X13, X14, X15

# ---------------- dimensions (m), front = -Y, press axis along X ----------------
AX_Z = 0.800                          # screw axis height
BT_Z0, BT_Z1 = 0.460, 0.540           # bench top
WHEEL_X, WHEEL_RO, WHEEL_RI, WHEEL_T = -0.468, 0.325, 0.268, 0.050
GRIP_R = 0.246                        # crank grip radius on the wheel
HOUS_X = (-0.300, -0.085)             # feed housing
CAGE_X = (-0.085, 0.185)              # slotted press cage (screw visible)
DIE_X = (0.185, 0.285)
BORE = 0.095                          # housing / die inner apothem
FL_R, CORE_R, FL_PITCH = 0.091, 0.054, 0.072
FL_X = (-0.100, 0.172)
BOT = (0.015, -0.378)                 # oil bottle
CH_A, CH_B = Vector((0.292, -0.010, 0.690)), Vector((0.548, -0.222, 0.548))   # cake chute: from the die, down and to the front
def chute_frame():
    t = (CH_B - CH_A).normalized(); e1 = Vector((-t.y, t.x, 0)).normalized(); up = t.cross(e1)
    return t, e1, up
CAKE_STACK = (0.482, -0.372)          # finished cakes stacked on the ground below the chute

def ax(x, ang, r):                    # point on a circle around the screw axis; ang 0 = front (-Y), 90 = up
    a = math.radians(ang)
    return Vector((x, -r * math.cos(a), AX_Z + r * math.sin(a)))

# ---------------- frame: bench, bearing, saddles, cake chute, hopper ----------------
def build_frame():
    P = Part('Frame')
    box(P, 'top', -0.405, 0.345, -0.200, 0.200, BT_Z0, BT_Z1, WOOD, ch=0.016)
    for fx, tx in ((-0.385, -0.335), (0.350, 0.285)):
        for sy in (-1, 1):
            leg(P, (fx, sy * 0.220, 0), (tx, sy * 0.145, 0.480), 0.118, 0.098)
    for sy in (-1, 1):
        beam(P, 'rail_x', (-0.372, sy * 0.198, 0.145), (0.335, sy * 0.198, 0.145), 0.052, 0.062, WOOD_D)
    for x in (-0.372, 0.336):
        beam(P, 'rail_y', (x, -0.198, 0.140), (x, 0.198, 0.140), 0.052, 0.055, WOOD_D)
    slab(P, 'shelf', -0.375, 0.340, -0.155, 0.155, 0.150, 0.178, WOOD_M, WOOD, ch=0.007)
    for x in (-0.345, 0.285):
        sweep(P, 'redcap', (x, -0.196, 0.500), (x, -0.215, 0.500), chamf_rect(0.052, 0.052, 0.007),
              [(0, 1, 0), (1, 1, 0.004)], RED, RED, RED, ref=(0, 0, 1))
    # bearing pedestal next to the flywheel
    extrude(P, 'bearing', [(-0.100, BT_Z1 - 0.002), (0.100, BT_Z1 - 0.002), (0.080, AX_Z + 0.040), (0.045, AX_Z + 0.075),
                           (-0.045, AX_Z + 0.075), (-0.080, AX_Z + 0.040)], -0.405, -0.340, WOOD_D, WOOD_M, axis='x')
    revolve(P, 'bush', [(-0.416, 0.052), (-0.404, 0.062), (-0.335, 0.062)], 8, METAL, axis='x', c=(0, 0, AX_Z), cap0=METAL_L, cap1=METAL)
    # wooden saddles under the barrel flanges
    for x in (-0.272, 0.209):
        slab(P, 'saddle', x - 0.030, x + 0.030, -0.105, 0.105, BT_Z1 - 0.002, 0.668, WOOD_M, WOOD, ch=0.010)
    # sloped cake chute on a strut at the outlet end
    cp = [(-.096, -.018), (.096, -.018), (.096, .017), (.078, .017), (.078, 0), (-.078, 0), (-.078, .017), (-.096, .017)]
    sweep(P, 'chute', CH_A, CH_B, cp, [(0, 1, 0), (1, 1, 0)], lambda j, k: (WOOD_M, WOOD_M, WOOD, WOOD_D, WOOD_D, WOOD_D, WOOD, WOOD_M)[k], WOOD, WOOD,
          ref=chute_frame()[1])
    mid = CH_A.lerp(CH_B, 0.60)
    beam(P, 'strut', (0.322, -0.060, 0.468), (mid.x, mid.y, mid.z - 0.016), 0.060, 0.052, WOOD_D)
    slab(P, 'die_seat', 0.270, 0.330, -0.085, 0.085, BT_Z1 - 0.002, 0.690, WOOD_D, WOOD_M, ch=0.008)
    # wooden seed hopper with a metal throat and rim
    hx = (HOUS_X[0] + HOUS_X[1]) / 2 - 0.002
    def sq(w, d, z): return [Vector((hx + x, y, z)) for x, y in chamf_rect(w, d, 0.014)]
    box(P, 'throat', hx - 0.062, hx + 0.062, -0.062, 0.062, AX_Z + 0.108, 0.975, METAL, METAL_L, ch=0.010)
    P.loft('hopper', [sq(0.130, 0.130, 0.968), sq(0.335, 0.330, 1.215), sq(0.335, 0.330, 1.248), sq(0.290, 0.285, 1.248), sq(0.115, 0.115, 1.012)],
           lambda j, k: (WOOD if k % 2 == 0 else WOOD_M, WOOD_D, WOOD_D, WOOD_M)[j], METAL, WOOD_D)
    P.torus_loft('rim', [sq(0.347, 0.342, 1.208), sq(0.353, 0.348, 1.212), sq(0.353, 0.348, 1.238), sq(0.318, 0.313, 1.238), sq(0.318, 0.313, 1.208)], METAL_D)
    return P

# ---------------- press chamber: feed housing, slotted cage, die, drip pan and oil spout ----------------
def build_chamber():
    P = Part('Chamber')
    def tube_x(name, x0, x1, ro, ri, slot, face, n=8, ch=0.008):
        prof = [(x0, ri), (x0, ro - ch), (x0 + ch, ro), (x1 - ch, ro), (x1, ro - ch), (x1, ri)] if ch else [(x0, ri), (x0, ro), (x1, ro), (x1, ri)]
        cols = (face, face, slot, face, face, METAL_D) if ch else (face, slot, face, METAL_D)
        revolve(P, name, prof, n, lambda j, k: cols[j], axis='x', c=(0, 0, AX_Z), closed=True)
    tube_x('housing', HOUS_X[0] + 0.012, HOUS_X[1], 0.118, BORE + 0.0015, METAL_D, METAL, ch=0)      # bores differ: no coplanar walls
    tube_x('flange_a', HOUS_X[0], HOUS_X[0] + 0.055, 0.136, BORE, METAL, METAL_L)
    tube_x('flange_b', HOUS_X[1] - 0.030, HOUS_X[1] + 0.010, 0.136, BORE, METAL, METAL_L)
    tube_x('flange_c', DIE_X[0], DIE_X[0] + 0.045, 0.136, BORE - 0.0012, METAL, METAL_L, ch=0)
    # tapering die at the cake end
    revolve(P, 'die', [(0.225, BORE), (0.225, 0.120), (0.300, 0.083), (0.318, 0.083), (0.318, 0.050), (0.225, 0.050)], 8,
            lambda j, k: (METAL_D, METAL_D, METAL, METAL_L, METAL_D, METAL_D)[j], axis='x', c=(0, 0, AX_Z), closed=True)
    # cage bars with open slots (oil runs out between them) and a middle ring
    for k in range(8):
        a = k * 45 + 22.5
        beam(P, 'bar', ax(CAGE_X[0] - 0.006, a, 0.1135), ax(CAGE_X[1] + 0.010, a, 0.1135), 0.025, 0.018, METAL_D,
             ref=ax(0, a, 1) - Vector((0, 0, AX_Z)), cap=METAL)
    revolve(P, 'ring', [(0.038, 0.128), (0.064, 0.128), (0.064, 0.1135), (0.038, 0.1135)], 8, METAL, axis='x', c=(0, 0, AX_Z), closed=True)
    # drip pan under the cage, filled with oil
    ps.basin_loft(P, 'pan', 0.050, -0.008, BT_Z1 - 0.002, 0.584, 0.592, (0.250, 0.250), (0.276, 0.286), (0.288, 0.298), (0.252, 0.262),
                  0.556, 0.030, METAL, METAL_L, METAL_D, OIL)
    # open oil spout from the pan, falling towards the bottle
    prof = [(-.045, -.016), (.045, -.016), (.045, .030), (.030, .030), (.030, 0), (-.030, 0), (-.030, .030), (-.045, .030)]
    sweep(P, 'spout', (BOT[0], -0.138, 0.568), (BOT[0], -0.352, 0.505), prof, [(0, 1, 0), (1, 1, 0)], METAL, METAL_L, METAL_L, ref=(1, 0, 0))
    return P

def hopper_x(): return (HOUS_X[0] + HOUS_X[1]) / 2 - 0.002

# ---------------- seeds heaped in the hopper ----------------
SEEDS = [(-.095, -.085, 1.228, 0), (-.022, -.098, 1.232, 40), (.062, -.082, 1.226, 105), (-.100, -.008, 1.236, 75),
         (-.034, -.030, 1.248, 130), (.040, -.026, 1.270, 15), (.098, .022, 1.244, 95), (-.070, .068, 1.240, 150),
         (-.002, .030, 1.285, 60), (.058, .080, 1.250, 170), (-.020, .100, 1.234, 30), (-.108, .100, 1.224, 55)]

def build_seeds():
    P = Part('Seeds')
    hx = hopper_x()
    def sq(w, z): return [Vector((hx + x, y, z)) for x, y in chamf_rect(w, w - 0.006, 0.02)]
    P.loft('heap', [sq(0.226, 1.135), sq(0.292, 1.214), sq(0.205, 1.262), sq(0.080, 1.296)], WOOD_DD, WOOD_DD, WOOD_DD)
    for i, (x, y, z, r) in enumerate(SEEDS):
        m = max(abs(x), abs(y))                                         # heap surface under the seed
        surf = 1.296 if m <= 0.040 else (1.296 - (m - 0.040) * 0.544 if m <= 0.1025 else 1.262 - (m - 0.1025) * 1.10)
        blob(P, 'seed', (hx + x, y, surf + 0.006 + (z - 1.22) * 0.08), 0.034, 0.022, 0.015, CREAM_B if i % 3 == 0 else (CAKE if i % 3 == 1 else CREAM_IN),
             math.radians(r), math.radians(12))
    return P

# ---------------- horizontal press screw ----------------
def build_screw():
    P = Part('Screw')
    rod(P, 'shaft', (-0.530, 0, AX_Z), (-0.255, 0, AX_Z), 0.026, METAL_L, n=8)
    rod(P, 'core', (-0.265, 0, AX_Z), (0.205, 0, AX_Z), CORE_R, WOOD_DD, n=10)
    # helical flight (right hand), 12 segments per turn
    seg = 10; turns = (FL_X[1] - FL_X[0]) / FL_PITCH; steps = round(turns * seg); rings = []
    for i in range(steps + 1):
        x = FL_X[0] + (FL_X[1] - FL_X[0]) * i / steps; a = 2 * math.pi * i / seg
        d = Vector((0, math.cos(a), math.sin(a)))
        c = Vector((x, 0, AX_Z))
        rings.append([c + d * (CORE_R - 0.006) + Vector((-0.019, 0, 0)), c + d * FL_R + Vector((-0.012, 0, 0)),
                      c + d * FL_R + Vector((0.012, 0, 0)), c + d * (CORE_R - 0.006) + Vector((0.019, 0, 0))])
    P.loft('flight', rings, lambda j, k: (METAL_L, CREAM_IN, METAL_L, WOOD_DD)[k], METAL, METAL)
    return P

# ---------------- red spoked flywheel with crank grip ----------------
def build_wheel():
    P = Part('Wheel')
    x0, x1 = WHEEL_X - WHEEL_T / 2, WHEEL_X + WHEEL_T / 2
    revolve(P, 'rim', [(x0, WHEEL_RI), (x1, WHEEL_RI), (x1, WHEEL_RO - 0.012), (x1 - 0.012, WHEEL_RO), (x0 + 0.012, WHEEL_RO),
                       (x0, WHEEL_RO - 0.012)], 16, lambda j, k: (RED_D, RED, RED, RED_D, RED, RED)[j], axis='x', c=(0, 0, AX_Z), closed=True)
    for k in range(4):
        a = math.radians(90 * k + 45); d = Vector((0, math.cos(a), math.sin(a))); c = Vector((WHEEL_X, 0, AX_Z))
        beam(P, 'spoke', c + d * 0.045, c + d * (WHEEL_RI + 0.012), 0.034, 0.048, RED, ref=(1, 0, 0), ch=0.009)
    revolve(P, 'hub', [(WHEEL_X - 0.052, 0.052), (WHEEL_X - 0.038, 0.068), (WHEEL_X + 0.034, 0.068), (WHEEL_X + 0.046, 0.054)], 8, METAL,
            axis='x', c=(0, 0, AX_Z), cap0=METAL_L, cap1=METAL)
    rod(P, 'nut', (WHEEL_X - 0.074, 0, AX_Z), (WHEEL_X - 0.048, 0, AX_Z), 0.032, METAL_L, n=6, ch=0.005)
    # crank grip at the top of the wheel in the rest pose
    pz = AX_Z + GRIP_R * math.sqrt(0.5); py = -GRIP_R * math.sqrt(0.5)
    k = Vector((WHEEL_X, py, pz))
    rod(P, 'boss', k + Vector((-0.036, 0, 0)), k + Vector((0.0, 0, 0)), 0.040, METAL, cap=METAL_L, n=8)
    rod(P, 'grip', k + Vector((-0.124, 0, 0)), k + Vector((-0.030, 0, 0)), 0.029, WOOD, cap=WOOD_D, n=8, ch=0.010)
    return P

# ---------------- pressed seed cake: pushed out of the die, on the chute, and stacked on the shelf ----------------
def cake(P, name, c, axis, r=0.074, h=0.030):
    a = Vector(axis).normalized()
    sweep(P, name, Vector(c) - a * h / 2, Vector(c) + a * h / 2, ngon(r, 8, math.pi / 8),
          [(0, 1, 0), (0.65, 1, 0), (1, 1, 0.008)], lambda j, k: WOOD_DD if j == 0 and k % 2 == 0 else CAKE,
          CAKE, CAKE, ref=(0, 1, 0))

def build_cakes():
    P = Part('Cakes')
    rod(P, 'extrude', (0.255, 0, AX_Z), (0.368, 0, AX_Z), 0.0548, CAKE, cap=WOOD_DD, n=8, ch=0.006)
    t, e1, nrm = chute_frame()
    for i, (q, side) in enumerate(((0.34, 0.008), (0.66, -0.009), (0.95, 0.006))):
        cake(P, 'disc', CH_A.lerp(CH_B, q) + nrm * 0.0195 + e1 * side, nrm, r=0.060, h=0.040)
    for i, (x, y) in enumerate(((0.0, 0.0), (0.008, -0.006), (-0.006, 0.007), (0.004, 0.002))):
        cake(P, 'stack', (CAKE_STACK[0] + x, CAKE_STACK[1] + y, 0.020 + i * 0.039), (0, 0, 1), r=0.086 - i * 0.003, h=0.040)
    return P

# ---------------- oil bottle with funnel on the ground, under the spout ----------------
def build_bottle():
    P = Part('Bottle')
    c = (BOT[0], BOT[1], 0)
    prof = [(0.0, 0.092), (0.018, 0.108), (0.150, 0.110), (0.205, 0.108), (0.268, 0.052), (0.288, 0.038), (0.340, 0.036)]
    revolve(P, 'glass', prof, 10, lambda j, k: OIL if j < 3 else GLASS, c=c, cap0=OIL, cap1=GLASS, ground=True)
    revolve(P, 'label', [(0.062, 0.107), (0.064, 0.114), (0.122, 0.114), (0.124, 0.107)], 10, CREAM, c=c, closed=True)
    revolve(P, 'funnel', [(0.326, 0.032), (0.366, 0.034), (0.430, 0.087), (0.430, 0.073), (0.378, 0.030)], 10,
            lambda j, k: (METAL, METAL, METAL_L, METAL_D, METAL_D)[j], c=c, closed=True)
    revolve(P, 'oil', [(0.380, 0.031), (0.406, 0.058)], 10, OIL, c=c, cap0=OIL, cap1=OIL)
    return P

def build_stream():
    P = Part('Stream')
    sweep(P, 'film', (BOT[0], -0.126, 0.5775), (BOT[0], -0.3515, 0.5112), [(-.0305, -.004), (.0305, -.004), (.0305, .007), (-.0305, .007)],
          [(0, 1, 0), (1, 1, 0)], OIL, OIL, OIL, ref=(1, 0, 0))
    path = [(-0.346, 0.5170), (-0.364, 0.505), (-0.374, 0.478), (-0.377, 0.440), (-0.378, 0.403)]
    ps.path_sweep(P, 'drip', [Vector((BOT[0], y, z)) for y, z in path], (1, 0, 0),
                  [(-0.0045, -0.011), (0.0045, -0.011), (0.0045, 0.011), (-0.0045, 0.011)], OIL, OIL)
    return P

st.add(build_frame())
st.add(build_chamber(), (0, 0, BT_Z1))
st.add(build_screw(), (0, 0, AX_Z))
st.add(build_wheel(), (WHEEL_X, 0, AX_Z))
st.add(build_seeds(), (hopper_x(), 0, 1.135))
st.add(build_cakes(), (0.255, 0, AX_Z))
st.add(build_bottle(), (BOT[0], BOT[1], 0))
st.add(build_stream(), (BOT[0], -0.138, 0.568))
# ================================ authored LOD1 (same parts and pivots, ~55 % of the triangles) ================================
# Built from the same dimensions: chamfers and small steps are removed, colour borders stay on polygon edges.
def lod_frame():
    P = Part('Frame')
    slab(P, 'top', -0.405, 0.345, -0.200, 0.200, BT_Z0, BT_Z1, WOOD, ch=0.012)
    for fx, tx in ((-0.385, -0.335), (0.350, 0.285)):
        for sy in (-1, 1):
            lleg(P, (fx, sy * 0.220, 0), (tx, sy * 0.145, 0.480), 0.118, 0.098)
    for sy in (-1, 1):
        lbeam(P, 'rail_x', (-0.372, sy * 0.198, 0.145), (0.335, sy * 0.198, 0.145), 0.052, 0.062, WOOD_D)
    for x in (-0.372, 0.336):
        lbeam(P, 'rail_y', (x, -0.198, 0.140), (x, 0.198, 0.140), 0.052, 0.055, WOOD_D)
    slab(P, 'shelf', -0.375, 0.340, -0.155, 0.155, 0.150, 0.178, WOOD_M, WOOD)
    for x in (-0.345, 0.285):
        lbeam(P, 'redcap', (x, -0.196, 0.500), (x, -0.215, 0.500), 0.050, 0.050, RED)
    extrude(P, 'bearing', [(-0.100, BT_Z1 - 0.002), (0.100, BT_Z1 - 0.002), (0.080, AX_Z + 0.040), (0.045, AX_Z + 0.075),
                           (-0.045, AX_Z + 0.075), (-0.080, AX_Z + 0.040)], -0.405, -0.340, WOOD_D, WOOD_M, axis='x')
    revolve(P, 'bush', [(-0.416, 0.058), (-0.335, 0.060)], 6, METAL, axis='x', c=(0, 0, AX_Z), cap0=METAL_L, cap1=METAL)
    for x in (-0.272, 0.209):
        slab(P, 'saddle', x - 0.030, x + 0.030, -0.105, 0.105, BT_Z1 - 0.002, 0.668, WOOD_M, WOOD)
    cp = [(-.096, -.018), (.096, -.018), (.096, .017), (.078, .017), (.078, 0), (-.078, 0), (-.078, .017), (-.096, .017)]
    sweep(P, 'chute', CH_A, CH_B, cp, [(0, 1, 0), (1, 1, 0)], lambda j, k: (WOOD_M, WOOD_M, WOOD, WOOD_D, WOOD_D, WOOD_D, WOOD, WOOD_M)[k],
          WOOD, WOOD, ref=chute_frame()[1])
    mid = CH_A.lerp(CH_B, 0.60)
    lbeam(P, 'strut', (0.322, -0.060, 0.468), (mid.x, mid.y, mid.z - 0.016), 0.060, 0.052, WOOD_D)
    slab(P, 'die_seat', 0.270, 0.330, -0.085, 0.085, BT_Z1 - 0.002, 0.690, WOOD_D, WOOD_M)
    hx = hopper_x()
    def sq(w, d, z): return [Vector((hx + x, y, z)) for x, y in ((w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2))]
    slab(P, 'throat', hx - 0.062, hx + 0.062, -0.062, 0.062, AX_Z + 0.108, 0.975, METAL, METAL_L)
    P.loft('hopper', [sq(0.128, 0.128, 0.968), sq(0.333, 0.328, 1.215), sq(0.333, 0.328, 1.248), sq(0.290, 0.285, 1.248), sq(0.115, 0.115, 1.012)],
           lambda j, k: (WOOD_M, WOOD_D, WOOD_D, WOOD_M)[j], METAL, WOOD_D)
    P.torus_loft('rim', [sq(0.351, 0.346, 1.208), sq(0.351, 0.346, 1.238), sq(0.318, 0.313, 1.238), sq(0.318, 0.313, 1.208)], METAL_D)
    return P

def lod_chamber():
    P = Part('Chamber')
    # feed housing with both of its flanges as one shell
    a0, a1, b0, b1 = HOUS_X[0], HOUS_X[0] + 0.055, HOUS_X[1] - 0.030, HOUS_X[1] + 0.010
    revolve(P, 'housing', [(a0, BORE), (a0, 0.136), (a1, 0.136), (a1, 0.118), (b0, 0.118), (b0, 0.136), (b1, 0.136), (b1, BORE)], 8,
            lambda j, k: (METAL_L, METAL, METAL_L, METAL_D, METAL_L, METAL, METAL_L, METAL_D)[j], axis='x', c=(0, 0, AX_Z), closed=True)
    # last flange and the tapering die as one shell
    revolve(P, 'die', [(0.185, 0.136), (0.230, 0.136), (0.230, 0.118), (0.300, 0.083), (0.318, 0.083), (0.318, 0.050), (0.185, BORE)], 8,
            lambda j, k: (METAL, METAL_L, METAL_D, METAL, METAL_L, METAL_D, METAL_L)[j], axis='x', c=(0, 0, AX_Z), closed=True)
    for k in range(8):
        a = k * 45 + 22.5
        lbeam(P, 'bar', ax(CAGE_X[0] - 0.006, a, 0.1135), ax(CAGE_X[1] + 0.010, a, 0.1135), 0.025, 0.018, METAL_D, cap=METAL,
              ref=ax(0, a, 1) - Vector((0, 0, AX_Z)))
    revolve(P, 'ring', [(0.038, 0.128), (0.064, 0.128), (0.051, 0.1135)], 8, METAL, axis='x', c=(0, 0, AX_Z), closed=True)
    def rect(w, d, z): return [Vector((x, -0.008 + y, z)) for x, y in ((0.050 + w / 2, -d / 2), (0.050 + w / 2, d / 2),
                                                                     (0.050 - w / 2, d / 2), (0.050 - w / 2, -d / 2))]
    P.loft('pan', [rect(0.250, 0.250, BT_Z1 - 0.002), rect(0.284, 0.294, 0.592), rect(0.252, 0.262, 0.592), rect(0.200, 0.210, 0.556)],
           lambda j, k: (METAL, METAL_L, METAL_D)[j], METAL, OIL)
    prof = [(-.045, -.016), (.045, -.016), (.045, .030), (.030, .030), (.030, 0), (-.030, 0), (-.030, .030), (-.045, .030)]
    sweep(P, 'spout', (BOT[0], -0.138, 0.568), (BOT[0], -0.352, 0.505), prof, [(0, 1, 0), (1, 1, 0)], METAL, METAL_L, METAL_L, ref=(1, 0, 0))
    return P

def lod_screw():
    P = Part('Screw')
    rod(P, 'shaft', (-0.530, 0, AX_Z), (-0.255, 0, AX_Z), 0.026, METAL_L, n=6)
    rod(P, 'core', (-0.265, 0, AX_Z), (0.205, 0, AX_Z), CORE_R, WOOD_DD, n=6)
    seg = 6; turns = (FL_X[1] - FL_X[0]) / FL_PITCH; steps = round(turns * seg); rings = []
    for i in range(steps + 1):
        x = FL_X[0] + (FL_X[1] - FL_X[0]) * i / steps; a = 2 * math.pi * turns * i / steps
        d = Vector((0, math.cos(a), math.sin(a))); c = Vector((x, 0, AX_Z))
        rings.append([c + d * (CORE_R - 0.012) + Vector((-0.019, 0, 0)), c + d * FL_R + Vector((-0.012, 0, 0)),
                      c + d * FL_R + Vector((0.012, 0, 0)), c + d * (CORE_R - 0.012) + Vector((0.019, 0, 0))])
    P.loft('flight', rings, lambda j, k: (METAL_L, CREAM_IN, METAL_L, WOOD_DD)[k], METAL, METAL)
    return P

def lod_wheel():
    P = Part('Wheel')
    x0, x1 = WHEEL_X - WHEEL_T / 2, WHEEL_X + WHEEL_T / 2
    revolve(P, 'rim', [(x0, WHEEL_RI), (x1, WHEEL_RI), (x1, WHEEL_RO - 0.003), (x0, WHEEL_RO - 0.003)], 16,
            lambda j, k: (RED_D, RED, RED_D, RED)[j], axis='x', c=(0, 0, AX_Z), closed=True)
    for k in range(4):
        a = math.radians(90 * k + 45); d = Vector((0, math.cos(a), math.sin(a))); c = Vector((WHEEL_X, 0, AX_Z))
        lbeam(P, 'spoke', c + d * 0.045, c + d * (WHEEL_RI + 0.012), 0.034, 0.048, RED, ref=(1, 0, 0))
    revolve(P, 'hub', [(WHEEL_X - 0.052, 0.062), (WHEEL_X + 0.046, 0.062)], 8, METAL, axis='x', c=(0, 0, AX_Z), cap0=METAL_L, cap1=METAL)
    rod(P, 'nut', (WHEEL_X - 0.074, 0, AX_Z), (WHEEL_X - 0.048, 0, AX_Z), 0.032, METAL_L, n=6)
    k = Vector((WHEEL_X, -GRIP_R * math.sqrt(0.5), AX_Z + GRIP_R * math.sqrt(0.5)))
    rod(P, 'boss', k + Vector((-0.036, 0, 0)), k, 0.040, METAL, cap=METAL_L, n=6)
    rod(P, 'grip', k + Vector((-0.124, 0, 0)), k + Vector((-0.030, 0, 0)), 0.030, WOOD, cap=WOOD_D, n=6)
    return P

LOD_SEEDS = (0, 2, 3, 5, 7, 8, 9, 11)                                      # indices into SEEDS

def lod_seeds():
    P = Part('Seeds')
    hx = hopper_x()
    def sq(w, z): return [Vector((hx + x, y, z)) for x, y in chamf_rect(w, w - 0.006, 0.02)]
    P.loft('heap', [sq(0.226, 1.135), sq(0.292, 1.214), sq(0.205, 1.262), sq(0.080, 1.296)], WOOD_DD, WOOD_DD, WOOD_DD)
    for i in LOD_SEEDS:
        x, y, z, r = SEEDS[i]; m = max(abs(x), abs(y))
        surf = 1.296 if m <= 0.040 else (1.296 - (m - 0.040) * 0.544 if m <= 0.1025 else 1.262 - (m - 0.1025) * 1.10)
        blob(P, 'seed', (hx + x, y, surf + 0.005 + (z - 1.22) * 0.08), 0.040, 0.027, 0.016,
             CREAM_B if i % 3 == 0 else (CAKE if i % 3 == 1 else CREAM_IN), math.radians(r), math.radians(12), n=4)
    return P

def lod_cakes():
    P = Part('Cakes')
    rod(P, 'extrude', (0.255, 0, AX_Z), (0.368, 0, AX_Z), 0.0548, CAKE, cap=WOOD_DD, n=8)
    def disc(name, c, axis, r, h):
        a = Vector(axis).normalized()
        sweep(P, name, Vector(c) - a * h / 2, Vector(c) + a * h / 2, ngon(r, 8, math.pi / 8), [(0, 1, 0), (1, 0.97, 0)],
              lambda j, k: WOOD_DD if k % 2 == 0 else CAKE, CAKE, CAKE, ref=(0, 1, 0))
    t, e1, nrm = chute_frame()
    for q, side in ((0.34, 0.008), (0.66, -0.009), (0.95, 0.006)):
        disc('disc', CH_A.lerp(CH_B, q) + nrm * 0.0195 + e1 * side, nrm, 0.060, 0.040)
    for i, (x, y) in enumerate(((0.0, 0.0), (0.008, -0.006), (-0.006, 0.007), (0.004, 0.002))):
        disc('stack', (CAKE_STACK[0] + x, CAKE_STACK[1] + y, 0.020 + i * 0.039), (0, 0, 1), 0.086 - i * 0.003, 0.040)
    return P

def lod_bottle():
    P = Part('Bottle')
    c = (BOT[0], BOT[1], 0)
    # the label is a whole colour band of the glass: straight borders at any distance
    prof = [(0.0, 0.095), (0.018, 0.109), (0.062, 0.112), (0.124, 0.112), (0.205, 0.108), (0.268, 0.052), (0.340, 0.036)]
    revolve(P, 'glass', prof, 10, lambda j, k: (OIL, OIL, CREAM, OIL, GLASS, GLASS)[j], c=c, cap0=OIL, cap1=GLASS, ground=True)
    revolve(P, 'funnel', [(0.326, 0.032), (0.366, 0.034), (0.430, 0.087), (0.430, 0.073), (0.378, 0.030)], 8,      # keeps the neck stem
            lambda j, k: (METAL, METAL, METAL_L, METAL_D, METAL_D)[j], c=c, closed=True)
    revolve(P, 'oil', [(0.380, 0.032), (0.406, 0.058)], 8, OIL, c=c, cap0=OIL, cap1=OIL)
    return P

def lod_stream():
    P = Part('Stream')
    sweep(P, 'film', (BOT[0], -0.126, 0.5775), (BOT[0], -0.3515, 0.5112), [(-.0305, -.004), (.0305, -.004), (.0305, .007), (-.0305, .007)],
          [(0, 1, 0), (1, 1, 0)], OIL, OIL, OIL, ref=(1, 0, 0))
    path = [(-0.346, 0.5170), (-0.373, 0.485), (-0.378, 0.403)]
    ps.path_sweep(P, 'drip', [Vector((BOT[0], y, z)) for y, z in path], (1, 0, 0),
                  [(-0.0045, -0.011), (0.0045, -0.011), (0.0045, 0.011), (-0.0045, 0.011)], OIL, OIL)
    return P

for _P in (lod_frame(), lod_chamber(), lod_screw(), lod_wheel(), lod_seeds(), lod_cakes(), lod_bottle(), lod_stream()):
    st.add_lod1(_P)
st.build((1800, 3500))
st.connectivity()
st.coplanar()
if 'tris' in sys.argv: st.tri_table()

def pose(deg):
    R = Matrix.Translation((0, 0, AX_Z)) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation((0, 0, -AX_Z))
    return {'Screw': R, 'Wheel': R}
allowed = {('Screw.shaft', 'Frame.bearing'), ('Screw.shaft', 'Frame.bush'),
           ('Screw.core', 'Cakes.extrude'), ('Wheel.hub', 'Screw.shaft'), ('Wheel.nut', 'Screw.shaft')}
st.motion('crank', [(f'{d} deg', pose(d)) for d in range(0, 360, 15)], allowed)

PREVIEW = dict(view=(-0.62, -1.0, 0.46), fill_h=0.86, fill_w=0.74)
if 'check' in sys.argv:
    out = os.path.join(tempfile.gettempdir(), 'FarmProcessing_check', 'STA10'); os.makedirs(out, exist_ok=True)
    print('ERRORS', st.errors)
    station_render.preview(list(st.obs.values()), os.path.join(out, 'draft.png'), **PREVIEW)
    print('draft', out)
else:
    st.finish(PREVIEW)
