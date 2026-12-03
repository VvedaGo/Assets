# ATT-04 Header_Corn (FMS_Mach_Header_Corn) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Header contract (unchanged): Feeder_Rear (0, 0.80, -1.30), interface 1.60 x 0.90; bbox 5.60 x 1.20 x 2.60, Y 0.10 up.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'ATT-04', PREFIX + 'Header_Corn'
FEEDER_REAR = (0.80, -1.30)
SNOUT_X = [-2.4 + 0.8 * i for i in range(7)]
ROW_X = [-2.0 + 0.8 * i for i in range(6)]
AUGER = (0.76, -0.70)                            # axis X at (y, z)
SNOUT_PIV = (0.955, -0.375)                      # (y, z) hinge of the lift-up divider hoods
ROLL_A, ROLL_B = (0.285, 0.93), (0.505, -0.30)   # (y, z) ends of the inclined stalk rolls
END_X0, END_X1 = 2.63, 2.785
ROLL_DX = 0.078


def plate_z(P, n, z0, z1, outline, face, side):
    zloft(P, n, [(z0, outline), (z1, outline)], side, face, face)


def frame_z(P, n, z0, z1, outer, inner, face, side, hole):
    rings = [[V(x, y, z0) for x, y in outer], [V(x, y, z1) for x, y in outer], [V(x, y, z1) for x, y in inner], [V(x, y, z0) for x, y in inner]]
    P.torus_loft(n, rings, lambda j, k: (side, face, hole, face)[j])


def cr(cx, cy, w, h, c):
    return [(cx + x, cy + y) for x, y in chamf_rect(w, h, c)]


def floor_y(z):
    """top of the sloped platform between Z -0.40 and 0.45"""
    return 0.42 + (0.20 - 0.42) * (z + 0.40) / 0.85


def frame_part(lod):
    P = Part('Frame')
    fy, fz = FEEDER_REAR
    plate_z(P, 'wall_l', -1.27, -1.132, [(-2.70, 0.10), (-0.70, 0.10), (-0.70, 1.05), (-2.70, 1.05)], RED_D, RED_D)
    plate_z(P, 'wall_r', -1.27, -1.132, [(0.70, 0.10), (2.70, 0.10), (2.70, 1.05), (0.70, 1.05)], RED_D, RED_D)
    plate_z(P, 'wall_low', -1.267, -1.135, [(-0.71, 0.102), (0.71, 0.102), (0.71, 0.45), (-0.71, 0.45)], RED_D, RED_D)
    plate_z(P, 'wall_top', -1.266, -1.134, [(-1.25, 1.048), (1.25, 1.048), (1.00, 1.30), (-1.00, 1.30)], RED_D, RED_D)
    plate_z(P, 'wall_head', -1.264, -1.136, [(-0.719, 1.038), (0.719, 1.038), (0.719, 1.053), (-0.719, 1.053)], RED_D, RED_D)
    plate_z(P, 'throat_back', -1.205, -1.175, cr(0, fy, 1.43, 0.73, 0.02), TYRE, TYRE)
    frame_z(P, 'throat_frame', fz + 0.001, -1.25, cr(0, fy, 1.60, 0.90, 0.06), cr(0, fy, 1.40, 0.70, 0.02), RED_D, RED, METAL_D)
    floor = [(0.45, 0.10), (0.45, 0.20), (-0.40, 0.42), (-0.85, 0.42), (-1.00, 0.58), (-1.14, 0.58), (-1.14, 0.10)]
    xprism(P, 'floor', -2.64, 2.64, floor, METAL, METAL_D)
    for s in (-1, 1):
        end = [(-1.26, 0.10), (0.85, 0.10), (1.22, 0.17), (0.95, 0.40), (0.15, 0.80), (-0.40, 1.05), (-1.26, 1.05)]
        xprism(P, f'end_wall{s}', s * END_X0, s * END_X1, end, RED, RED)
        xprism(P, f'stripe{s}', s * (END_X1 - 0.005), s * 2.80, [(0.80, 0.30), (0.95, 0.38), (0.15, 0.78), (0.00, 0.70)], SIGNAL)
        xprism(P, f'tip{s}', s * (END_X1 - 0.005), s * 2.799, [(0.95, 0.13), (1.20, 0.17), (1.02, 0.30)], SIGNAL)
        box(P, f'guard{s}', s * (END_X1 - 0.005), s * 2.798, 0.24, 0.78, -1.12, -0.50, METAL_D)
        box(P, f'reflector{s}', s * (END_X1 - 0.005), s * 2.794, 0.88, 0.98, -1.18, -1.04, LAMP)
        # rear: top beam, gearbox of the row drive, parking foot
        box(P, f'beam{s}', s * 0.98, s * 2.66, 0.92, 1.02, -1.298, -1.255, RED)
        box(P, f'gearbox{s}', s * 1.55, s * 1.95, 0.30, 0.62, -1.296, -1.25, METAL_D)
    if not lod:
        for s in (-1, 1):
            rod(P, f'shaft{s}', (s * 0.82, 0.46, -1.283), (s * 2.60, 0.46, -1.283), 0.016, METAL_L, METAL_L, 6)
            rod(P, f'gear_hub{s}', (s * 1.75, 0.46, -1.299), (s * 1.75, 0.46, -1.28), 0.085, METAL, METAL_L, 10)
            for i, x in enumerate((1.12, 2.30)):
                box(P, f'rib{s}_{i}', s * (x - 0.045), s * (x + 0.045), 0.16, 0.93, -1.293, -1.262, RED)
            tube_path(P, f'hose{s}', [(s * 0.80, 1.12, -1.25), (s * 1.12, 1.075, -1.285), (s * 2.25, 1.075, -1.285), (s * 2.60, 0.80, -1.272)], 0.014, RUBBER)
            for k in range(3):
                rod(P, f'guard_bolt{s}_{k}', (s * 2.79, 0.34 + 0.17 * k, -0.62), (s * 2.7995, 0.34 + 0.17 * k, -0.62), 0.022, METAL_L, METAL_L, 6)
        box(P, 'name_plate', -0.36, 0.36, 1.14, 1.23, -1.280, -1.260, CREAM)
    # row channels: dark gathering strip on the platform under each pair of rolls
    for i, x in enumerate(ROW_X):
        sweep(P, f'strip{i}', V(x, floor_y(0.44) + 0.004, 0.44), V(x, floor_y(-0.36) + 0.004, -0.36), chamf_rect(0.30, 0.035, 0.006),
              [(0, 1, 0), (1, 1, 0)], METAL_D, METAL_D, METAL_D, ref=(1, 0, 0))
        if lod: continue
        for s in (-1, 1):
            for k, t in enumerate((0.12, 0.34, 0.56, 0.78)):
                z = 0.40 - 0.76 * t; y = floor_y(z) + 0.028
                a = V(x + s * 0.155, y, z); wire(P, f'tooth{i}_{s}_{k}', a, a + V(-s * 0.032, 0.012, 0.035), 0.016, SIGNAL)
        for s in (-1, 1):
            box(P, f'bearing{i}_{s}', x + s * ROLL_DX - 0.035, x + s * ROLL_DX + 0.035, 0.40, 0.545, -0.37, -0.31, RUBBER)
    return P


def snout_part(i, x, lod):
    P = Part(f'Snout_{i + 1}')
    def sec(z, hw, y0, ys, yr):
        return [V(x - hw, y0, z), V(x + hw, y0, z), V(x + hw, ys, z), V(x, yr, z), V(x - hw, ys, z)]
    rings = [sec(-0.372, 0.222, 0.435, 0.80, 0.995), sec(0.40, 0.218, 0.195, 0.52, 0.68),
             sec(1.10, 0.10, 0.14, 0.25, 0.30), sec(1.299, 0.02, 0.17, 0.19, 0.20)]
    P.loft('hood', rings, lambda j, k: SIGNAL if j == 2 else ((RED_D, RED_D, RED, RED, RED_D)[k]), RED_D, SIGNAL)
    rod(P, 'hinge', (x - 0.14, SNOUT_PIV[0], SNOUT_PIV[1]), (x + 0.14, SNOUT_PIV[0], SNOUT_PIV[1]), 0.032, METAL_D, METAL_D, 6 if lod else 8)
    if not lod:
        sweep(P, 'ridge', V(x, 0.988, -0.34), V(x, 0.683, 0.395), chamf_rect(0.040, 0.026, 0.005), [(0, 1, 0), (1, 1, 0)], CREAM, CREAM_D, CREAM_D, ref=(1, 0, 0))
        rod(P, 'handle', (x - 0.07, 0.585, 0.64), (x + 0.07, 0.585, 0.64), 0.014, METAL_L, METAL_L, 6)
    return P, (x, SNOUT_PIV[0], SNOUT_PIV[1])


def roll_part(n, x, side, lod):
    """stalk roll: inclined core with a spiral flight; spins about its own axis"""
    P = Part(f'StalkRoll_{n:02d}')
    p0, p1 = V(x, ROLL_A[0], ROLL_A[1]), V(x, ROLL_B[0], ROLL_B[1])
    rod(P, 'core', p0, p1, 0.040, METAL, METAL_D, 5 if lod else 8)
    rod(P, 'nose', p0 + (p0 - p1).normalized() * 0.10, p0 + (p1 - p0).normalized() * 0.02, 0.022, METAL_L, METAL_L, 5 if lod else 8)
    if not lod: helix_along(P, 'flight', p0.lerp(p1, 0.04), p0.lerp(p1, 0.90), 0.034, 0.068, 2.5 * side, 0.020, METAL_L, METAL_L, 7)
    return P, tuple(p0.lerp(p1, 0.5))


def auger_part(lod):
    P = Part('Auger_Cross')
    ay, az = AUGER
    rod(P, 'tube', (-2.50, ay, az), (2.50, ay, az), 0.145, METAL, METAL_D, 8 if lod else 12)
    for s in (-1, 1):
        rod(P, f'journal{s}', (s * 2.49, ay, az), (s * 2.65, ay, az), 0.050, METAL_D, METAL_D, 6 if lod else 8)
    seg = 6 if lod else 11
    helix_x(P, 'flight_l', ay, az, -2.47, -0.34, 0.135, 0.262, 3.5, 0.028, METAL_L, CREAM, seg, 0.0, 1)
    helix_x(P, 'flight_r', ay, az, 2.44, 0.31, 0.135, 0.262, 3.5, 0.028, METAL_L, CREAM, seg, 0.0, 1)
    rod(P, 'drum', (-0.29, ay, az), (0.29, ay, az), 0.175, METAL_D, METAL_D, 8 if lod else 12)
    for i in range(4 if lod else 8):
        t = i * 2.4; x = -0.23 + 0.46 * i / (3 if lod else 7)
        wire(P, f'finger{i}', xz_pt(ay, az, 0.16, t, x), xz_pt(ay, az, 0.265, t, x), 0.020, SIGNAL)
    return P


def specs(lod):
    out = [PartSpec(frame_part(lod)), PartSpec(auger_part(lod), (0, AUGER[0], AUGER[1]))]
    for i, x in enumerate(SNOUT_X):
        P, piv = snout_part(i, x, lod); out.append(PartSpec(P, piv))
    n = 0
    for x in ROW_X:
        for side in (-1, 1):
            n += 1
            P, piv = roll_part(n, x + side * ROLL_DX, side, lod); out.append(PartSpec(P, piv))
    return out


m = assemble(NAME, specs(0), specs(1), [('Feeder_Rear', None, V(0, FEEDER_REAR[0], FEEDER_REAR[1]))])
report(m, budget=6000)
print('== travel')
for i in (1, 4, 7):
    travel_check(m, f'Snout_{i}', (1, 0, 0), (-15, -35), ['Frame', 'Auger_Cross'], 'lift hood')
run_checks(m, ID)
