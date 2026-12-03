# EQP-01 GrainAuger (FMS_Mach_GrainAuger) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged: Hitch_Front, Auger_Out, tube line, wheels, bbox 1.60 x 5.01 x 10.73.
# New: intake screw in the hopper, grate, drive motor with belt and pulleys, winch with handle, parking stand, LOD1.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'EQP-01', PREFIX + 'GrainAuger'
HF = (0.55, 5.252)
TA, TB = V(0, 0.75, 3.602), V(0, 4.55, -4.848)
TR = 0.27
WHEEL = dict(d=0.70, w=0.30, x=0.65, y=0.35, z=-0.798, lugs=12)
HOOD_EXT = 0.155
CLAMP_T = 0.568
AUGER_OUT = (0.0, 4.144, -5.089)
SCREW_Y = 0.855
D = (TB - TA).normalized()
UP = D.cross(V(1, 0, 0)).normalized()            # perpendicular to the tube, pointing up
if UP.y < 0: UP = -UP
MOTOR_T = 0.80
PUL_BIG = TA.lerp(TB, 0.935) + UP * 0.40
PUL_SMALL = TA.lerp(TB, MOTOR_T) + UP * 0.46
WINCH = (-0.40, 1.62, -0.915)
JACK = (0.20, 0.50, 4.56)


def tube_pt(t):
    return TA.lerp(TB, t)


def hr(y, hx, z0, z1, c):
    a, b = hx, (z1 - z0) / 2; cz = (z0 + z1) / 2
    return [V(x, y, cz + z) for x, z in chamf_rect(2 * a, 2 * b, c)]


def frame_part(lod):
    P = Part('Frame')
    n = 8 if lod else 12
    sweep(P, 'tube', tube_pt(0.046), TB, ngon(TR, n, math.pi / n), [(0, 1, 0), (1, 1, 0)], METAL_L, METAL_D, METAL_D, ref=(1, 0, 0))
    for i, (t, r, l) in enumerate(((0.07, 0.31, 0.06), (0.30, 0.305, 0.07), (0.55, 0.305, 0.07), (0.78, 0.305, 0.07), (1.0, 0.32, 0.06))):
        c = tube_pt(t)
        a, b = ((c - D * l, c + D * 0.012) if t == 1.0 else (c - D * l, c + D * l))
        sweep(P, f'band{i}', a, b, ngon(r, n, math.pi / n), [(0, 1, 0), (1, 1, 0)], METAL_D, METAL_D, METAL_D, ref=(1, 0, 0))
    p0 = TB - D * 0.04; p1 = TB + D * HOOD_EXT; p2 = p1 + V(0, -0.45, -0.10)
    sq = [(-0.28, -0.28), (0.28, -0.28), (0.28, 0.28), (-0.28, 0.28)]
    path_sweep(P, 'hood', [p0, p1, p2], (1, 0, 0), sq, METAL, METAL_D)
    for s in (-1, 1):
        for k in range(2):
            o = p1 + V(0, -0.10 - 0.16 * k, 0.06)
            xprism(P, f'stripe{s}{k}', s * 0.279, s * 0.292, [(o.z + 0.10, o.y + 0.10), (o.z + 0.10, o.y + 0.18), (o.z - 0.12, o.y - 0.04), (o.z - 0.12, o.y - 0.12)], SIGNAL)
    rings = [hr(0.50, 0.25, 3.352, 3.852, 0.04), hr(1.24, 0.70, 2.902, 4.302, 0.08), hr(1.30, 0.66, 2.942, 4.262, 0.07),
             hr(1.30, 0.63, 2.972, 4.232, 0.06), hr(0.58, 0.20, 3.402, 3.802, 0.03)]
    P.loft('hopper', rings, lambda j, k: (RED, RED, RED, RED_D)[j], RED_D, METAL_D)
    for i in range(3 if lod else 6):
        x = -0.50 + 1.0 * i / (2 if lod else 5)
        box(P, f'grate{i}', x - 0.016, x + 0.016, 1.262, 1.292, 2.955, 4.25, METAL_D)
    for i, z in enumerate((3.25, 3.95)):
        box(P, f'grate_cross{i}', -0.64, 0.64, 1.255, 1.280, z - 0.018, z + 0.018, METAL_D)
    hy, hz = HF
    box(P, 'drawbar', -0.06, 0.06, hy - 0.06, hy + 0.06, 2.952, hz - 0.30, METAL)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.062, hy + 0.062, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    box(P, 'hopper_saddle', -0.30, 0.30, hy - 0.07, 0.52, 3.302, 3.902, METAL_D)
    box(P, 'jack_mount', 0.045, JACK[0] - 0.035, JACK[1] - 0.025, JACK[1] + 0.055, JACK[2] - 0.04, JACK[2] + 0.04, METAL_D)
    c = tube_pt(CLAMP_T)
    sweep(P, 'clamp', c - D * 0.14, c + D * 0.14, chamf_rect(0.64, 0.64, 0.06), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
    wy, wz = WHEEL['y'], WHEEL['z']
    rod(P, 'axle', (-0.62, wy, wz), (0.62, wy, wz), 0.05, METAL_D, METAL_D, 6 if lod else 8)
    leg_top = c.y - 0.26
    for s in (-1, 1):
        box(P, f'axle_bracket{s}', s * 0.32, s * 0.46, wy - 0.08, wy + 0.10, wz - 0.08, wz + 0.08, METAL_D)
        sweep(P, f'leg{s}', V(s * 0.39, wy + 0.05, wz), V(s * 0.22, leg_top, c.z), chamf_rect(0.11, 0.11, 0.015), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 0, 1))
    t = 0.45
    yc = wy + 0.05 + (leg_top - wy - 0.05) * t; xc = 0.39 + (0.22 - 0.39) * t; zc = wz + (c.z - wz) * t
    box(P, 'leg_cross', -xc - 0.02, xc + 0.02, yc - 0.05, yc + 0.05, zc - 0.05, zc + 0.05, RED)
    sweep(P, 'brace', V(-0.29, 0.66, 3.42), V(-0.29, c.y - 0.05, c.z + 0.08), chamf_rect(0.09, 0.09, 0.012), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
    # winch bracket on the left leg
    box(P, 'winch_plate', -0.345, -0.29, WINCH[1] - 0.11, WINCH[1] + 0.11, WINCH[2] - 0.10, WINCH[2] + 0.10, METAL_D)
    # motor cradle on the tube, motor and belt guard struts
    for tag, p in (('m', PUL_SMALL), ('b', PUL_BIG)):
        base = p - UP * (0.46 if tag == 'm' else 0.40)
        for s in (-1, 1):
            rod(P, f'post_{tag}{s}', tuple(base + UP * 0.22 + V(s * 0.12, 0, 0)), tuple(p + V(s * 0.12, 0, 0)), 0.024, METAL_D, METAL_D, 6)
        rod(P, f'shaft_{tag}', tuple(p - V(0.15, 0, 0)), tuple(p + V(0.235, 0, 0)), 0.028, METAL_L, METAL_L, 6 if lod else 8)
    rod(P, 'motor', tuple(PUL_SMALL - V(0.30, 0, 0)), tuple(PUL_SMALL - V(0.02, 0, 0)), 0.15, RED, METAL_D, 8 if lod else 14)
    if lod: return P
    for k, x in enumerate((-0.26, -0.21, -0.16, -0.11)):
        rod(P, f'motor_fin{k}', tuple(PUL_SMALL + V(x, 0, 0)), tuple(PUL_SMALL + V(x + 0.018, 0, 0)), 0.17, RED_D, RED_D, 14)
    for side in (-1, 1):
        off = UP * (0.115 * side)
        rod(P, f'belt{side}', tuple(PUL_SMALL + off * 0.80 + V(0.195, 0, 0)), tuple(PUL_BIG + off * 1.55 + V(0.195, 0, 0)), 0.014, RUBBER, RUBBER, 6)
    rod(P, 'cable', (WINCH[0] + 0.02, WINCH[1] + 0.08, WINCH[2]), tuple(tube_pt(0.86) - UP * 0.30 - V(0.18, 0, 0)), 0.009, METAL_L, METAL_L, 6)
    for s in (-1, 1):
        box(P, f'reflector{s}', s * 0.575, s * 0.66, 0.97, 1.05, 2.93, 2.99, SIGNAL)
    tube_path(P, 'power', [tuple(PUL_SMALL - V(0.20, 0, 0) - UP * 0.15), tuple(tube_pt(0.65) - V(0.30, 0, 0)), tuple(tube_pt(0.30) - V(0.285, 0, 0)), (-0.34, 1.25, 2.96)], 0.016, RUBBER)
    return P


def screw_part(lod):
    """intake screw in the hopper, axis Z"""
    P = Part('Intake_Screw')
    a, b = V(0, SCREW_Y, 3.27), V(0, SCREW_Y, 4.02)
    rod(P, 'shaft', a, b, 0.045, METAL_L, METAL_L, 6 if lod else 8)
    helix_along(P, 'flight', a.lerp(b, 0.03), a.lerp(b, 0.90), 0.040, 0.175, 2.6, 0.022, METAL, CREAM, 6 if lod else 12)
    return P


def pulley_part(nm, c, r, lod):
    P = Part(nm)
    x = 0.195
    ring_wheel(P, 'rim', tuple(c + V(x, 0, 0)), (1, 0, 0), r, 0.022, METAL_D, 8 if lod else 16)
    rod(P, 'hub', tuple(c + V(x - 0.035, 0, 0)), tuple(c + V(x + 0.045, 0, 0)), 0.048, METAL, SIGNAL, 6 if lod else 10)
    for k in range(2 if lod else 3):
        t = math.pi * k / (2 if lod else 3)
        u = V(0, math.cos(t), math.sin(t)) * (r - 0.008)
        wire(P, f'spoke{k}', c + V(x + 0.002 * k, 0, 0) - u, c + V(x + 0.002 * k, 0, 0) + u, 0.018, CREAM)
    return P, tuple(c)


def winch_part(lod):
    P = Part('Winch')
    x, y, z = WINCH
    rod(P, 'drum', (x - 0.025, y, z), (x + 0.062, y, z), 0.075, METAL, METAL_D, 8 if lod else 12)
    rod(P, 'flange', (x - 0.040, y, z), (x - 0.020, y, z), 0.115, METAL_D, METAL, 8 if lod else 14)
    wire(P, 'crank', V(x - 0.055, y, z), V(x - 0.055, y + 0.21, z), 0.022, METAL_L)
    rod(P, 'grip', (x - 0.15, y + 0.19, z), (x - 0.05, y + 0.19, z), 0.020, SIGNAL, SIGNAL, 6)
    return P


def jack_part(lod):
    P = Part('Jack')
    x, y, z = JACK
    rod(P, 'pivot', (x - 0.05, y, z), (x + 0.055, y, z), 0.028, METAL_D, METAL_L, 6)
    rod(P, 'leg', (x, y + 0.045, z), (x, 0.045, z), 0.036, METAL_L, METAL_L, 6 if lod else 8)
    box(P, 'foot', x - 0.095, x + 0.095, 0.0, 0.05, z - 0.095, z + 0.095, METAL_D)
    return P


def wheel_part(nm, s, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=0.055, lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(frame_part(lod)), PartSpec(screw_part(lod), (0, SCREW_Y, 3.645)), PartSpec(winch_part(lod), WINCH), PartSpec(jack_part(lod), JACK)]
    for nm, c, r in (('Pulley_Motor', PUL_SMALL, 0.095), ('Pulley_Drive', PUL_BIG, 0.178)):
        P, piv = pulley_part(nm, c, r, lod); out.append(PartSpec(P, piv))
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P, c = wheel_part(nm, s, lod); out.append(PartSpec(P, c))
    return out


m = assemble(NAME, specs(0), specs(1), [('Hitch_Front', None, V(0, *HF)), ('Auger_Out', None, V(*AUGER_OUT))])
report(m, budget=5000)
print('== travel')
travel_check(m, 'Winch', (1, 0, 0), (90, 180, 270), ['Frame', 'Wheel_L'], 'crank')
travel_check(m, 'Jack', (1, 0, 0), (45, 90), ['Frame'], 'stow')
run_checks(m, ID)
