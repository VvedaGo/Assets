# HRV-02 Baler_Round (FMS_Mach_Baler_Round) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged from the first version: Hitch_Front, PTO_Front, Bale_Out, Tailgate and Pickup hinges, wheels, bbox
# 2.72 x 2.45 x 4.52. The chamber is now a real shell: with the tailgate open the rollers and the bale are visible.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'HRV-02', PREFIX + 'Baler_Round'
HF = (0.55, 2.15)
PTO_F = (0.70, 2.30)
BALE_OUT = (0.90, -2.15)
CY, CZ, R, X = 1.45, -0.90, 0.90, 0.82
TG_PIV = (2.35, -0.90)
PU_PIV = (0.55, 0.10)
PU_C = (0.48, 0.90)
WHEEL = dict(d=1.00, w=0.50, x=1.10, y=0.50, z=-0.70, lugs=14)
ROLL_R = 0.745
BALE_R = 0.655
RAM_A, RAM_B = (0.875, 2.17, -0.665), (0.875, 1.30, -1.42)               # |x|: tailgate rams
NET = (1.80, 0.075)


def arc_at(a, r, x, dz=0.0):
    return V(x, CY + r * math.sin(math.radians(a)), CZ + dz + r * math.cos(math.radians(a)))


def half_chamber(P, tag, a0, a1, dz, lod):
    """curved wall (shell) plus the two side plates of one half; open towards the other half"""
    n = 8 if not lod else 4
    sec = [(-X, R - 0.062), (-X + 0.06, R), (X - 0.06, R), (X, R - 0.062), (X, R - 0.085), (-X, R - 0.085)]
    rings = [[arc_at(a0 + (a1 - a0) * k / n, r, x, dz) for x, r in sec] for k in range(n + 1)]
    def col(j, k):
        mid = a0 + (a1 - a0) * (j + 0.5) / n
        if k >= 3: return METAL_D
        return RED if k == 1 and math.sin(math.radians(mid)) > -0.1 else RED_D
    P.loft(f'{tag}_wall', rings, col, RED_D, RED_D)
    for s in (-1, 1):
        prof = [(CZ + dz + (R - 0.07) * math.cos(math.radians(a0 + (a1 - a0) * k / n)), CY + (R - 0.07) * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        xprism(P, f'{tag}_side{s}', s * (X - 0.062), s * (X - 0.016), prof, RED, RED)
    for i, xb in enumerate((-0.45, 0.0, 0.45)):
        pts = [arc_at(a0 + 1.5 + (a1 - a0 - 3) * k / n, R + 0.008, xb, dz) for k in range(n + 1)]
        path_sweep(P, f'{tag}_band{i}', pts, (1, 0, 0), [(-0.014, -0.038), (0.014, -0.038), (0.014, 0.038), (-0.014, 0.038)], METAL, METAL)


def body_part(lod):
    P = Part('Body')
    half_chamber(P, 'front', -90, 90, 0.0, lod)
    rod(P, 'hinge_shaft', (-0.90, TG_PIV[0] + 0.02, TG_PIV[1]), (0.90, TG_PIV[0] + 0.02, TG_PIV[1]), 0.045, METAL, METAL_D, 6 if lod else 8)
    for x in (-0.86, 0.0, 0.86):
        tbox(P, f'knuckle{x}', x - 0.05, x + 0.05, TG_PIV[0] - 0.04, TG_PIV[0] + 0.10, TG_PIV[1] + 0.005, TG_PIV[1] + 0.12, 0.02, METAL, METAL, METAL_D)
    for s in (-1, 1):
        box(P, f'ram_boss{s}', s * 0.80, s * 0.915, 2.11, 2.23, -0.73, -0.60, METAL_D)
        box(P, f'beam{s}', s * 0.52, s * 0.68, 0.45, 0.60, -1.70, 0.34, METAL)
        box(P, f'axle_hanger{s}', s * 0.51, s * 0.69, 0.44, 0.61, WHEEL['z'] - 0.08, WHEEL['z'] + 0.08, METAL_D)
        arch(P, f'fender{s}', WHEEL['z'], WHEEL['y'], 0.60, 0.06, s * 0.835, s * 1.36, (20, 60, 100, 140, 160) if not lod else (20, 90, 160))
        box(P, f'fender_bracket{s}', s * 0.80, s * 0.86, 0.95, 1.10, -0.40, -0.25, RED_D)
        beam_z = 0.10
        sweep(P, f'ramp{s}', V(s * 0.60, 0.50, -1.66), V(s * 0.60, 0.22, -2.20), chamf_rect(0.10, 0.08, 0.012), [(0, 1, 0), (1, 1, 0)], METAL, METAL, METAL, ref=(1, 0, 0))
    box(P, 'front_cross', -0.67, 0.67, 0.452, 0.598, 0.22, 0.33, METAL)
    rod(P, 'axle', (-1.06, WHEEL['y'], WHEEL['z']), (1.06, WHEEL['y'], WHEEL['z']), 0.06, METAL_D, METAL_D, 6 if lod else 8)
    box(P, 'ramp_bar', -0.66, 0.66, 0.18, 0.27, -2.2609, -2.17, METAL)
    # drive housing and net wrap unit on the chamber front
    tbox(P, 'drive_box', -0.45, 0.45, 1.15, 1.58, -0.12, 0.30, 0.05, RED, RED_D, RED_D)
    for s in (-1, 1):
        xprism(P, f'net_bracket{s}', s * 0.57, s * 0.63, [(-0.20, 1.62), (0.19, 1.66), (0.19, 1.87), (-0.20, 2.02)], METAL_D)
    # drawbar: red A arms over the pickup, grey tip with the shared eye, PTO stub, stand
    hy, hz = HF
    for s in (-1, 1):
        path_sweep(P, f'drawbar{s}', [V(s * 0.62, 1.05, -0.15), V(s * 0.42, 1.02, 1.30), V(s * 0.07, hy + 0.01, hz - 0.28)],
                   (0, 1, 0), [(-0.055, -0.058), (0.055, -0.058), (0.055, 0.058), (-0.055, 0.058)], lambda j, k: RED if k == 2 else RED_D, RED_D)
    box(P, 'drawbar_cross', -0.47, 0.47, 0.98, 1.05, 1.20, 1.28, RED_D)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    rod(P, 'pto_stub', (0, 0.665, 1.74), (0, 0.665, 1.86), 0.042, METAL_D, METAL_L, 6 if lod else 10)
    rod(P, 'pto_guard', (0, 0.665, 1.64), (0, 0.665, 1.755), 0.072, SIGNAL, METAL_D, 6 if lod else 10)
    rod(P, 'pto_shaft', (0, 0.665, 1.66), (0, 1.30, 0.28), 0.030, METAL_D, METAL_D, 6)
    box(P, 'pto_rest', -0.025, 0.025, 0.575, 0.64, 1.70, 1.76, METAL_D)
    jack(P, 0.17, hy + 0.02, hz - 0.50, lod, 'stand')
    box(P, 'stand_arm', 0.0, 0.19, hy - 0.035, hy + 0.035, hz - 0.535, hz - 0.465, METAL_D)
    if lod: return P
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.05, hy + 0.09, hz - 0.30), (s * 0.20, 0.99, 1.28), (s * 0.48, 1.17, 0.10), (s * 0.66, 1.62, -0.07), (s * 0.84, 2.12, -0.60)], 0.016, RUBBER)
        rod(P, f'gauge{s}', (s * (X - 0.02), 1.72, -0.52), (s * (X + 0.015), 1.72, -0.52), 0.11, CREAM, CREAM, 12)
        rod(P, f'gauge_pin{s}', (s * (X + 0.012), 1.72, -0.52), (s * (X + 0.030), 1.78, -0.50), 0.014, RED, RED, 6)
        rod(P, f'sprocket{s}', (s * (X - 0.02), 0.98, -0.60), (s * (X + 0.022), 0.98, -0.60), 0.13, METAL_D, METAL, 12)
    box(P, 'twine_lid', -0.33, 0.33, 1.575, 1.61, -0.06, 0.23, CREAM)
    return P


def tailgate_part(lod):
    P = Part('Tailgate')
    half_chamber(P, 'rear', 90, 270, -0.004, lod)
    for s in (-1, 1):
        for i, st in enumerate(([(-1.55, 1.30), (-1.66, 1.43), (-1.33, 1.99), (-1.22, 1.86)], [(-1.36, 0.92), (-1.50, 1.06), (-1.14, 1.62), (-1.00, 1.48)])):
            xprism(P, f'stripe{s}{i}', s * (X - 0.022), s * (X - 0.004), st, SIGNAL, SIGNAL)
        box(P, f'ram_foot{s}', s * (X - 0.03), s * 0.91, RAM_B[1] - 0.065, RAM_B[1] + 0.065, RAM_B[2] - 0.06, RAM_B[2] + 0.06, METAL_D)
    # latch bar and lamps on the rear face
    box(P, 'latch_bar', -0.80, 0.80, 0.80, 0.86, -1.665, -1.60, METAL_D)
    tail_lamps(P, 0.55, 1.45, CZ - R - 0.052, lod)
    if not lod:
        box(P, 'plate', -0.22, 0.22, 1.12, 1.28, -1.815, -1.78, CREAM)
    return P


def roller_part(n, a, parent, lod):
    P = Part(f'Roller_{n:02d}')
    c = arc_at(a, ROLL_R, 0.0, -0.004 if parent == 'Tailgate' else 0.0)
    rod(P, 'drum', (-0.775, c.y, c.z), (0.775, c.y, c.z), 0.058, METAL, METAL_D, 5 if lod else 8)
    if not lod:
        for k in range(4):
            t = math.pi / 2 * k
            wire(P, f'rib{k}', xz_pt(c.y, c.z, 0.060, t, -0.70 + 0.004 * k), xz_pt(c.y, c.z, 0.060, t, 0.70 - 0.004 * k), 0.017, METAL_L)
    return P, (0, c.y, c.z)


def bale_part(lod):
    """round bale in the chamber (straw): hide it or roll it out through Bale_Out"""
    P = Part('Load_Bale')
    seg = 10 if lod else 18
    rod(P, 'bale', (-0.69, CY, CZ), (0.69, CY, CZ), BALE_R, GRAIN, GRAIN, seg)
    if not lod:
        for s in (-1, 1):
            for k, r in enumerate((0.50, 0.33, 0.16)):
                ring_wheel(P, f'coil{s}_{k}', (s * 0.693, CY, CZ), (1, 0, 0), r, 0.016 + 0.001 * k, WOOD, 16)
        for k, x in enumerate((-0.42, 0.0, 0.42)):
            ring_wheel(P, f'twine{k}', (x, CY, CZ), (1, 0, 0), BALE_R - 0.004, 0.010, CREAM, 18)
    return P


def pickup_part(lod):
    P = Part('Pickup')
    py, pz = PU_PIV; cy, cz = PU_C
    rod(P, 'hinge', (-0.835, py, pz), (0.835, py, pz), 0.04, METAL_D, METAL_D, 6 if lod else 8)
    for s in (-1, 1):
        sweep(P, f'arm{s}', V(s * 0.775, py, pz), V(s * 0.775, cy, cz), chamf_rect(0.05, 0.10, 0.01), [(0, 1, 0), (1, 1, 0)], METAL_D, METAL_D, METAL_D, ref=(1, 0, 0))
        xprism(P, f'shield{s}', s * 0.802, s * 0.862, [(0.30, 0.40), (1.00, 0.28), (1.23, 0.48), (1.18, 0.66), (0.92, 0.86), (0.30, 0.84)], RED, RED_D)
    xprism(P, 'guard', -0.808, 0.808, [(0.20, 0.82), (0.70, 0.885), (0.88, 0.865), (0.88, 0.825), (0.70, 0.84), (0.20, 0.775)], RED_D, RED_D)
    rod(P, 'guard_bar', (-0.84, 0.56, 1.245), (0.84, 0.56, 1.245), 0.026, METAL_D, METAL_D, 6)
    for s in (-1, 1):
        wire(P, f'bar_arm{s}', V(s * 0.83, 0.555, 1.245), V(s * 0.83, 0.58, 1.12), 0.022, METAL_D)
    return P


def rotor_part(lod):
    """pickup reel with spring tines, spins inside the Pickup frame"""
    P = Part('Pickup_Rotor')
    cy, cz = PU_C
    rod(P, 'drum', (-0.748, cy, cz), (0.748, cy, cz), 0.165, METAL, METAL_D, 8 if lod else 12)
    rows, per = (5, 5) if lod else (6, 9)
    for k in range(rows):
        t = 2 * math.pi * k / rows + 0.3
        for i in range(per):
            x = -0.65 + 1.30 * i / (per - 1) + (0.035 if k % 2 else -0.035)
            a, b, c = xz_pt(cy, cz, 0.17, t, x), xz_pt(cy, cz, 0.255, t + 0.05, x), xz_pt(cy, cz, 0.325, t + 0.40, x)
            if lod:
                wire(P, f'tine{k}_{i}', a, c, 0.017, SIGNAL)
            else:
                wire(P, f'tine{k}_{i}a', a, b, 0.013, SIGNAL)
                wire(P, f'tine{k}_{i}b', b - (c - b).normalized() * 0.007, c, 0.0115, SIGNAL)
    return P


def net_part(lod):
    P = Part('Net_Roll')
    y, z = NET
    rod(P, 'roll', (-0.54, y, z), (0.54, y, z), 0.105, CREAM, CREAM_D, 8 if lod else 14)
    rod(P, 'spindle', (-0.60, y, z), (0.60, y, z), 0.030, METAL_L, METAL_L, 6)
    if not lod:
        for k in range(3):
            t = 2 * math.pi * k / 3
            wire(P, f'seam{k}', xz_pt(y, z, 0.106, t, -0.50 + 0.004 * k), xz_pt(y, z, 0.106, t, 0.50 - 0.004 * k), 0.007, CREAM_D)
    return P, (0, y, z)


def wheel_part(nm, s, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=0.075, lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(body_part(lod)), PartSpec(tailgate_part(lod), (0,) + TG_PIV), PartSpec(pickup_part(lod), (0,) + PU_PIV),
           PartSpec(rotor_part(lod), (0,) + PU_C, parent=None if lod else 'Pickup'), PartSpec(bale_part(lod), (0, CY, CZ))]
    P, piv = net_part(lod); out.append(PartSpec(P, piv))
    n = 0
    for parent, angles in ((None, (-62, -31, 0, 31, 58)), ('Tailgate', (121, 150, 180, 210, 241))):
        for a in angles:
            n += 1
            P, piv = roller_part(n, a, parent, lod); out.append(PartSpec(P, piv, parent=None if lod else parent))
    add_rams(out, [(tag, (s * RAM_A[0], RAM_A[1], RAM_A[2]), (s * RAM_B[0], RAM_B[1], RAM_B[2]), None, 'Tailgate', 0.036)
                   for tag, s in (('L', -1), ('R', 1))], lod, METAL)
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P, c = wheel_part(nm, s, lod); out.append(PartSpec(P, c))
    return out


EMPTIES = [('Hitch_Front', None, V(0, *HF)), ('PTO_Front', None, V(0, *PTO_F)), ('Bale_Out', None, V(0, *BALE_OUT))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=8000)
print('== travel')
travel_check(m, 'Tailgate', (1, 0, 0), (20, 45, 80), ['Body', 'Wheel_L', 'Wheel_R', 'Load_Bale'], 'open')
travel_check(m, 'Pickup', (1, 0, 0), (-8, -4, 3), ['Body', 'Wheel_L', 'Wheel_R'], 'lift / lower')
run_checks(m, ID)
