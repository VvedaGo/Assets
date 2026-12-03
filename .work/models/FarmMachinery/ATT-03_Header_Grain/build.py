# ATT-03 Header_Grain (FMS_Mach_Header_Grain) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# One run builds LOD0 and LOD1. Geometry in UNITY coordinates; root on the ground at the footprint centre.
# Header contract (unchanged): Feeder_Rear (0, 0.80, -1.05), interface rectangle 1.60 x 0.90 in the plane Z -1.05,
# root = combine Feeder_Front + (0, -0.80, +1.05).
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'ATT-03', PREFIX + 'Header_Grain'
FEEDER_REAR = (0.80, -1.05)
FRAME_GAP = 0.001
AUGER = (0.70, -0.45)                            # axis X at (y, z)
ARM = (1.25, -0.70)                              # Reel_Arm hinge axis X at (y, z)
REEL = (0.95, 0.45)                              # reel axle (y, z)
REEL_R, REEL_HALF = 0.52, 2.85
END_X0, END_X1 = 2.98, 3.08
RAM_A, RAM_B = (2.915, 0.72, -0.855), (2.915, 1.035, -0.13)   # |x|, mirrored: reel lift rams
KNIFE = (0.0, 0.20, 0.915)


def plate_z(P, n, z0, z1, outline, s_face, s_side):
    zloft(P, n, [(z0, outline), (z1, outline)], s_side, s_face, s_face)


def frame_z(P, n, z0, z1, outer, inner, face, side, hole):
    """rectangular ring between z0 and z1 (outer / inner outlines with equal point counts)"""
    rings = [[V(x, y, z0) for x, y in outer], [V(x, y, z1) for x, y in outer], [V(x, y, z1) for x, y in inner], [V(x, y, z0) for x, y in inner]]
    P.torus_loft(n, rings, lambda j, k: (side, face, hole, face)[j])


def cr(cx, cy, w, h, c):
    return [(cx + x, cy + y) for x, y in chamf_rect(w, h, c)]


def frame_part(lod):
    P = Part('Frame')
    fy, fz = FEEDER_REAR
    # rear wall in five pieces around the throat, raised centre above it
    plate_z(P, 'wall_l', -1.02, -0.882, [(-3.05, 0.10), (-0.70, 0.10), (-0.70, 1.15), (-3.05, 1.15)], RED_D, RED_D)
    plate_z(P, 'wall_r', -1.02, -0.882, [(0.70, 0.10), (3.05, 0.10), (3.05, 1.15), (0.70, 1.15)], RED_D, RED_D)
    plate_z(P, 'wall_low', -1.017, -0.885, [(-0.71, 0.102), (0.71, 0.102), (0.71, 0.45), (-0.71, 0.45)], RED_D, RED_D)
    plate_z(P, 'wall_top', -1.016, -0.884, [(-1.25, 1.148), (1.25, 1.148), (1.00, 1.42), (-1.00, 1.42)], RED_D, RED_D)
    plate_z(P, 'wall_head', -1.014, -0.886, [(-0.719, 1.14), (0.719, 1.14), (0.719, 1.153), (-0.719, 1.153)], RED_D, RED_D)
    plate_z(P, 'throat_back', -0.955, -0.925, cr(0, fy, 1.43, 0.73, 0.02), TYRE, TYRE)
    frame_z(P, 'throat_frame', fz + FRAME_GAP, -1.00, cr(0, fy, 1.60, 0.90, 0.06), cr(0, fy, 1.40, 0.70, 0.02), RED_D, RED, METAL_D)
    # platform floor from the cutter bar up to the auger trough and the rear wall
    floor = [(0.86, 0.12), (0.86, 0.17), (0.05, 0.25), (-0.20, 0.22), (-0.70, 0.24), (-0.89, 0.55), (-0.89, 0.12)]
    xprism(P, 'floor', -3.00, 3.00, floor, RED, RED_D)
    for s in (-1, 1):
        end = [(-1.01, 0.10), (0.60, 0.10), (0.60, 0.55), (-0.27, 1.025), (-1.01, 1.025)]
        xprism(P, f'end_wall{s}', s * END_X0, s * END_X1, end, RED, RED)
        # crop divider: long pointed nose with an orange tip and a deflector rod over it
        P.loft(f'divider{s}', [[V(s * (END_X0 + 0.004), y, z) for y, z in ((0.104, 0.585), (0.545, 0.585), (0.30, 0.80))],
                               [V(s * (END_X1 - 0.004), y, z) for y, z in ((0.104, 0.585), (0.545, 0.585), (0.30, 0.80))]],
               RED_D, RED, RED)
        sweep(P, f'nose{s}', V(s * 3.03, 0.215, 0.62), V(s * 3.03, 0.155, 1.05), chamf_rect(0.085, 0.17, 0.02),
              [(0, 1, 0), (1, 0.16, 0)], SIGNAL, SIGNAL, SIGNAL, ref=(1, 0, 0))
        if not lod:
            tube_path(P, f'deflector{s}', [(s * 3.03, 0.52, 0.55), (s * 3.03, 0.62, 0.82), (s * 3.03, 0.30, 1.03)], 0.018, METAL_L)
        # outer face: drive guard, stripe, reflector, skid shoe
        xprism(P, f'stripe{s}', s * (END_X1 - 0.004), s * 3.099, [(-0.18, 0.88), (0.47, 0.465), (0.47, 0.55), (-0.18, 0.965)], SIGNAL)
        box(P, f'guard{s}', s * (END_X1 - 0.004), s * 3.10, 0.24, 0.78, -0.90, -0.30, METAL_D)
        box(P, f'reflector{s}', s * (END_X1 - 0.004), s * 3.094, 0.92, 1.01, -0.96, -0.82, LAMP)
        box(P, f'shoe{s}', s * 2.72, s * 2.96, 0.10, 0.128, -0.55, 0.72, METAL_D)
        box(P, f'arm_post{s}', s * 2.955, s * 3.065, 1.00, 1.31, ARM[1] - 0.085, ARM[1] + 0.085, RED_D)
        box(P, f'ram_base{s}', s * 2.875, s * 2.99, RAM_A[1] - 0.075, RAM_A[1] + 0.06, -0.895, -0.82, METAL_D)
        # rear: heavy top beam and parking feet
        box(P, f'beam{s}', s * 0.98, s * 3.02, 1.02, 1.135, -1.047, -1.005, RED)
    if not lod:
        for s in (-1, 1):
            for i, x in enumerate((1.15, 1.85, 2.55)):
                box(P, f'rib{s}_{i}', s * (x - 0.045), s * (x + 0.045), 0.16, 1.03, -1.043, -1.01, RED)
            tube_path(P, f'hose{s}', [(s * 0.78, 1.20, -0.99), (s * 1.10, 1.185, -1.035), (s * 2.35, 1.185, -1.035),
                                     (s * 2.80, 1.10, -1.036), (s * 2.915, 0.80, -0.875)], 0.019, RUBBER)
            for k in range(3):
                rod(P, f'guard_bolt{s}_{k}', (s * 3.088, 0.34 + 0.17 * k, -0.40), (s * 3.106, 0.34 + 0.17 * k, -0.40), 0.022, METAL_L, METAL_L, 6)
        box(P, 'name_plate', -0.38, 0.38, 1.24, 1.34, -1.032, -1.010, CREAM)
    # cutter bar with pointed guard fingers
    box(P, 'cutter_bar', -2.995, 2.995, 0.102, 0.188, 0.80, 0.92, METAL_D)
    box(P, 'knife_rail', -2.99, 2.99, 0.186, 0.196, 0.80, 0.845, METAL)
    n = 20 if lod else 39
    for i in range(n):
        x = -2.83 + 5.66 * i / (n - 1)
        w = 0.055 if lod else 0.034
        tri = lambda y: [V(x - w, y, 0.91), V(x + w, y, 0.91), V(x, y, 1.045)]
        P.loft(f'finger{i}', [tri(0.118), tri(0.178)], METAL_L, METAL, METAL)
    return P


def knife_part(lod):
    """oscillating sickle: triangular sections riding on the guard fingers; slides along X (+-0.04)"""
    P = Part('Knife')
    box(P, 'strip', -2.86, 2.86, 0.197, 0.213, 0.855, 0.915, METAL_L)
    n = 19 if lod else 38
    for i in range(n):
        x = -2.83 + 5.66 * (i + 0.5) / n
        w = 0.12 if lod else 0.064
        tri = lambda y: [V(x - w, y, 0.905), V(x + w, y, 0.905), V(x, y, 0.995)]
        P.loft(f'section{i}', [tri(0.200), tri(0.210)], CREAM, CREAM, CREAM)
    return P


def auger_part(lod):
    P = Part('Auger_Cross')
    ay, az = AUGER
    rod(P, 'tube', (-2.862, ay, az), (2.862, ay, az), 0.235, METAL, METAL_D, 8 if lod else 14)
    for s in (-1, 1):
        rod(P, f'journal{s}', (s * 2.85, ay, az), (s * 3.00, ay, az), 0.058, METAL_D, METAL_D, 6 if lod else 10)
    seg = 7 if lod else 14
    helix_x(P, 'flight_l', ay, az, -2.85, -0.55, 0.225, 0.35, 3.5, 0.030, METAL_L, CREAM, seg, 0.0, 1)
    helix_x(P, 'flight_r', ay, az, 2.82, 0.52, 0.225, 0.35, 3.5, 0.030, METAL_L, CREAM, seg, 0.0, 1)
    rod(P, 'drum', (-0.50, ay, az), (0.50, ay, az), 0.262, METAL_D, METAL_D, 8 if lod else 14)
    # retracting feed fingers in the middle, in front of the throat
    count = 6 if lod else 14
    for i in range(count):
        t = i * 2.4; x = -0.42 + 0.84 * i / (count - 1)
        wire(P, f'finger{i}', xz_pt(ay, az, 0.24, t, x), xz_pt(ay, az, 0.352, t, x), 0.022, SIGNAL)
    return P


def arm_part(lod):
    P = Part('Reel_Arm')
    hy, hz = ARM; ry, rz = REEL
    for s in (-1, 1):
        sweep(P, f'arm{s}', V(s * 3.005, hy, hz - 0.06), V(s * 3.005, ry - 0.02, rz + 0.07), chamf_rect(0.095, 0.14, 0.02),
              [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
        box(P, f'ram_lug{s}', s * 2.87, s * 2.975, RAM_B[1] - 0.045, RAM_B[1] + 0.065, RAM_B[2] - 0.055, RAM_B[2] + 0.055, METAL_D)
        if not lod:
            rod(P, f'bearing{s}', (s * 3.03, ry, rz), (s * 3.098, ry, rz), 0.10, METAL, METAL_L, 10)
            rod(P, f'pivot{s}', (s * 3.03, hy, hz), (s * 3.09, hy, hz), 0.065, METAL_D, METAL_L, 8)
    rod(P, 'brace', (-3.0, hy, hz), (3.0, hy, hz), 0.052, RED_D, RED_D, 6 if lod else 8)
    return P


def reel_part(lod):
    P = Part('Reel')
    ry, rz = REEL; R = REEL_R
    rod(P, 'axle', (-3.02, ry, rz), (3.02, ry, rz), 0.045, METAL_D, METAL_D, 6 if lod else 8)
    for k, x in enumerate((-REEL_HALF, -0.95, 0.95, REEL_HALF)):
        if lod and abs(x) < 1: continue
        end = abs(x) > 1
        if end:
            pts = [V(x, ry + R * math.sin(2 * math.pi * i / 8), rz + R * math.cos(2 * math.pi * i / 8)) for i in range(8)]
            path_sweep(P, f'rim{k}', pts, (1, 0, 0), [(0.028, 0.028), (-0.028, 0.028), (-0.028, -0.028), (0.028, -0.028)],
                       RED, RED, closed=True)
        for i in range(4):
            a = math.pi * i / 4
            d = V(0, math.sin(a), math.cos(a)); off = V(0.003 * i, 0, 0)
            wire(P, f'spoke{k}_{i}', V(x, ry, rz) + off - d * (R - 0.004), V(x, ry, rz) + off + d * (R - 0.004), 0.024, RED_D)
        rod(P, f'hub{k}', (x - 0.062, ry, rz), (x + 0.062, ry, rz), 0.085, METAL_D, METAL, 6 if lod else 10)
    for k in range(8):
        a = 2 * math.pi * k / 8
        y, z = ry + R * math.sin(a), rz + R * math.cos(a)
        rod(P, f'bar{k}', (-REEL_HALF - 0.014, y, z), (REEL_HALF + 0.014, y, z), 0.033, METAL, METAL_D, 6)
        if lod: continue
        # spring tines, trailing along the circle (radius stays inside the auger clearance)
        t = V(0, math.cos(a), -math.sin(a)); u = V(0, math.sin(a), math.cos(a))
        for i in range(17):
            x = -2.60 + 5.20 * i / 16
            root = V(x, y, z)
            wire(P, f'tine{k}_{i}', root, root + t * 0.135 - u * 0.012, 0.014, SIGNAL)
    return P


def specs(lod):
    out = [PartSpec(frame_part(lod)),
           PartSpec(knife_part(lod), KNIFE),
           PartSpec(auger_part(lod), (0, AUGER[0], AUGER[1])),
           PartSpec(arm_part(lod), (0, ARM[0], ARM[1])),
           PartSpec(reel_part(lod), (0, REEL[0], REEL[1]), parent=None if lod else 'Reel_Arm')]
    add_rams(out, [(tag, (s * RAM_A[0], RAM_A[1], RAM_A[2]), (s * RAM_B[0], RAM_B[1], RAM_B[2]), None, 'Reel_Arm', 0.036)
                   for tag, s in (('L', -1), ('R', 1))], lod, METAL_D)
    return out


m = assemble(NAME, specs(0), specs(1), [('Feeder_Rear', None, V(0, FEEDER_REAR[0], FEEDER_REAR[1]))])
report(m, budget=5000)
print('== travel')
travel_check(m, 'Reel_Arm', (1, 0, 0), (-16, -10, -5, 2), ['Frame', 'Auger_Cross', 'Knife'], 'reel lift / lower')
ay, az = AUGER; ry, rz = REEL
print(f'  reel/auger swept clearance {math.hypot(ry - ay, rz - az) - (REEL_R + 0.034) - 0.353:.3f} m')
run_checks(m, ID)
