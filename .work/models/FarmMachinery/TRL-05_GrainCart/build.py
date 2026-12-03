# TRL-05 GrainCart (FMS_Mach_GrainCart) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged: Hitch_Front, PTO_Front, Auger_Unload pivot and unfold (-150 deg about Y in Unity), Auger_Out, wheels, bbox
# 3.64 x 3.60 x 6.81. The hopper is open: with Load_Grain off the floor auger is visible.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'TRL-05', PREFIX + 'GrainCart'
HF = (0.55, 3.295)
PTO_F = (0.70, 3.445)
WHEEL = dict(d=1.80, w=0.60, x=1.50, y=0.90, z=-1.605, lugs=16, lug_h=0.12)
YB, YM, YT, XB, XT = 1.00, 2.55, 3.00, 0.70, 1.45
ZB0, ZB1, ZT0, ZT1 = -2.305, 0.195, -3.405, 0.495
T = 0.08
AUG_B = (-1.15, 1.30, 0.755)
AUG_E = (1.20, 3.38, 0.755)
OUT = (1.32, 2.95, 0.755)
FLAP = (1.425, 2.955, 0.755)                     # hinge of the spout flap, axis Z
FLOOR_AUG_Y = 1.27
JACK = (0.185, 0.80, 1.72)


def hring(y, hx, z0, z1, c):
    a, b = hx, (z1 - z0) / 2; cz = (z0 + z1) / 2
    return [V(x, y, cz + z) for x, z in chamf_rect(2 * a, 2 * b, c)]


def lerp_wall(f):
    """outer wall of the sloped part at height fraction f (0 bottom, 1 slope break): (half width, z0, z1)"""
    return XB + (XT - XB) * f, ZB0 + (ZT0 - ZB0) * f, ZB1 + (ZT1 - ZB1) * f


def hopper_part(lod):
    P = Part('Hopper')
    rings = [hring(YB, XB, ZB0, ZB1, 0.10), hring(YM, XT, ZT0, ZT1, 0.14), hring(YT - 0.05, XT, ZT0, ZT1, 0.14),
             hring(YT, XT - 0.05, ZT0 + 0.05, ZT1 - 0.05, 0.12), hring(YT, XT - T, ZT0 + T, ZT1 - T, 0.10),
             hring(YM, XT - T, ZT0 + T, ZT1 - T, 0.10), hring(YB + T, XB - T, ZB0 + T, ZB1 - T, 0.06)]
    P.loft('hopper', rings, lambda j, k: (RED_D, RED, RED, METAL_L, METAL_D, METAL_D)[j], RED_D, METAL_D)
    for s in (-1, 1):
        box(P, f'rim_bar{s}', s * (XT - 0.03), s * (XT + 0.045), YT - 0.11, YT - 0.015, ZT0 + 0.16, ZT1 - 0.16, METAL)
        box(P, f'reflector{s}', s * 1.14, s * 1.34, YT - 0.012, YT + 0.06, ZT0 + 0.06, ZT0 + 0.20, SIGNAL)
        box(P, f'beam{s}', s * 0.42, s * 0.62, 0.80, 1.02, -2.605, 0.695, METAL)
        for z in (-2.155, -0.005):
            box(P, f'post{s}{z}', s * 0.50, s * 0.66, 0.98, 1.30, z - 0.08, z + 0.08, METAL)
        box(P, f'axle_block{s}', s * 0.40, s * 0.64, 0.78, 1.03, WHEEL['z'] - 0.12, WHEEL['z'] + 0.12, METAL_D)
        arch(P, f'mudguard{s}', WHEEL['z'], WHEEL['y'], 1.03, 0.07, s * 1.18, s * 1.82, (10, 45, 80, 115, 150, 170) if not lod else (10, 90, 170), RUBBER, RUBBER)
        box(P, f'mg_bracket{s}', s * 0.95, s * 1.20, 1.75, 1.90, WHEEL['z'] - 0.08, WHEEL['z'] + 0.08, METAL_D)
        # stiffening ribs: on the vertical band and down the sloped walls
        for i, z in enumerate((-2.55, -1.60, -0.55)):
            if lod and i == 1: continue
            box(P, f'rib_top{s}_{i}', s * (XT - 0.01), s * (XT + 0.032), YM + 0.005, YT - 0.12, z - 0.045, z + 0.045, RED_D)
            hx0 = lerp_wall(0.12)[0]; hx1 = lerp_wall(0.99)[0]
            sweep(P, f'rib_low{s}_{i}', V(s * (hx0 + 0.008), YB + 0.19, -1.30 + (z + 1.30) * 0.62), V(s * (hx1 + 0.008), YM - 0.015, z),
                  chamf_rect(0.052, 0.08, 0.008), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
    rod(P, 'axle', (-1.42, WHEEL['y'], WHEEL['z']), (1.42, WHEEL['y'], WHEEL['z']), 0.10, METAL_D, METAL_D, 6 if lod else 10)
    box(P, 'cross_front', -0.43, 0.43, 0.82, 1.00, 0.495, 0.645, METAL)
    bx, by, bz = AUG_B
    tbox(P, 'aug_saddle', bx - 0.20, bx + 0.20, 0.85, by - 0.225, bz - 0.22, bz + 0.20, 0, METAL_D, METAL_D, METAL_D)
    box(P, 'aug_saddle_arm', bx - 0.06, -0.60, 0.86, 1.00, bz - 0.10, bz + 0.04, METAL_D)
    box(P, 'aug_rest', 0.92, 1.18, 2.75, 2.93, ZT1 - 0.02, bz - 0.20, METAL)
    # drawbar, gearbox, PTO
    hy, hz = HF
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.52, 0.90, 0.595), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    zc = 1.695; f = (zc - 0.595) / (hz - 0.28 - 0.595); xc = 0.52 + (0.07 - 0.52) * f; yc = 0.90 + (hy + 0.01 - 0.90) * f
    box(P, 'drawbar_cross', -xc, xc, yc - 0.06, yc + 0.06, zc - 0.06, zc + 0.06, METAL)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    tbox(P, 'gearbox', -0.15, 0.15, hy + 0.05, hy + 0.33, hz - 0.80, hz - 0.50, 0.03, RUBBER, RUBBER, RUBBER)
    rod(P, 'pto_stub', (0, PTO_F[0], hz - 0.51), (0, PTO_F[0], hz - 0.35), 0.045, METAL_D, METAL_L, 6 if lod else 10)
    rod(P, 'pto_guard', (0, PTO_F[0], hz - 0.505), (0, PTO_F[0], hz - 0.43), 0.080, SIGNAL, METAL_D, 6 if lod else 10)
    rod(P, 'drive_shaft', (-0.08, 0.76, hz - 0.78), (bx + 0.10, 0.98, bz + 0.16), 0.040, METAL_D, METAL_D, 6)
    box(P, 'jack_mount', 0.10, JACK[0] - 0.035, JACK[1] - 0.04, JACK[1] + 0.04, JACK[2] - 0.045, JACK[2] + 0.045, METAL_D)
    # rear lamp bar under the overhang and ladder on the sloped rear wall
    box(P, 'lamp_bar', -1.02, 1.02, 0.95, 1.01, -2.63, -2.575, METAL_D)
    tail_lamps(P, 0.88, 0.98, -2.675, lod)
    if lod: return P
    for x in (-0.46, -0.14):
        rod(P, f'ladder_rail{x}', (x, 1.21, -2.52), (x, 2.46, -3.40 + 0.03), 0.022, METAL_L, METAL_L, 6)
    for i in range(6):
        f = (i + 0.5) / 6; y = 1.21 + 1.25 * f; z = -2.52 - 0.85 * f
        box(P, f'rung{i}', -0.47, -0.13, y - 0.016, y + 0.016, z - 0.024, z + 0.024, METAL)
    for i, f in enumerate((0.07, 0.93)):
        y = 1.21 + 1.25 * f; z = -2.52 - 0.85 * f
        for x in (-0.46, -0.14):
            rod(P, f'standoff{i}{x}', (x, y, z), (x, y + 0.10, z + 0.14), 0.014, METAL_D, METAL_D, 6)
    box(P, 'plate', 0.12, 0.52, 0.80, 0.945, -2.640, -2.610, CREAM)
    box(P, 'plate_arm', 0.28, 0.36, 0.92, 0.97, -2.62, -2.595, METAL_D)
    # weigh scale display on the front wall, hoses along the drawbar
    hx, z0, z1 = lerp_wall(0.62)
    box(P, 'display', 0.20, 0.62, 1.88, 2.14, z1 + 0.02, z1 + 0.13, RUBBER)
    box(P, 'display_screen', 0.235, 0.585, 1.915, 2.105, z1 + 0.125, z1 + 0.143, GLASS)
    for k, x in enumerate((0.29, 0.38, 0.47)):
        box(P, f'digit{k}', x, x + 0.05, 1.965, 2.055, z1 + 0.14, z1 + 0.152, LAMP)
    rod(P, 'display_arm', (0.41, 1.89, z1 + 0.06), (0.41, 1.60, lerp_wall(0.40)[2] - 0.04), 0.026, METAL_D, METAL_D, 6)
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.06, hy + 0.09, hz - 0.30), (s * 0.20, 0.90, 2.40), (s * 0.40, 1.02, 1.30), (s * 0.45, 1.20, 0.38)], 0.017, RUBBER)
        rod(P, f'side_lamp{s}', (s * (XT + 0.005), YM + 0.20, ZT1 - 0.24), (s * (XT + 0.052), YM + 0.20, ZT1 - 0.24), 0.045, SIGNAL, SIGNAL, 10)
    return P


def load_part(lod):
    P = Part('Load_Grain')
    t = T + 0.045
    rings = [hring(YB + T + 0.012, XB - t, ZB0 + t, ZB1 - t, 0.06), hring(YM + 0.01, XT - t, ZT0 + t, ZT1 - t, 0.12),
             hring(YT - 0.24, XT - t - 0.004, ZT0 + t + 0.004, ZT1 - t - 0.004, 0.12), hring(YT - 0.13, XT - 0.65, ZT0 + 0.75, ZT1 - 0.65, 0.25)]
    P.loft('heap', rings, GRAIN, GRAIN, GRAIN)
    return P


def floor_auger_part(lod):
    P = Part('Floor_Auger')
    y = FLOOR_AUG_Y; a, b = V(0, y, -2.17), V(0, y, 0.062)
    rod(P, 'shaft', a, b, 0.055, METAL_L, METAL_L, 6 if lod else 10)
    helix_along(P, 'flight', a.lerp(b, 0.02), a.lerp(b, 0.96), 0.048, 0.17, 5.0, 0.026, METAL_L, CREAM, 6 if lod else 12)
    return P


def auger_part(lod):
    P = Part('Auger_Unload')
    b, e = V(*AUG_B), V(*AUG_E)
    d = (e - b).normalized()
    n = 8 if lod else 12
    tbox(P, 'base_housing', b.x - 0.17, b.x + 0.17, b.y - 0.22, b.y + 0.12, b.z - 0.17, b.z + 0.17, 0.04, METAL_D, METAL_D, METAL_D)
    sweep(P, 'tube', b + d * 0.05, e, ngon(0.215, n, math.pi / n), [(0, 1, 0), (1, 1, 0)], METAL_L, METAL_D, METAL_D, ref=(0, 0, 1))
    for i, tt in enumerate((0.20, 0.52, 0.82)):
        c = b.lerp(e, tt)
        sweep(P, f'band{i}', c - d * 0.045, c + d * 0.045, ngon(0.245, n, math.pi / n), [(0, 1, 0), (1, 1, 0)],
              SIGNAL if i == 2 else METAL_D, METAL_D, METAL_D, ref=(0, 0, 1))
    tbox(P, 'spout_housing', e.x - 0.10, e.x + 0.24, e.y - 0.18, e.y + 0.22, e.z - 0.17, e.z + 0.17, 0.04, METAL_D, METAL_D, METAL_D)
    P.loft('chute', [yring(e.y - 0.17, 0.115, e.z - 0.115, e.z + 0.115, e.x + 0.115), yring(e.y - 0.405, 0.095, e.z - 0.095, e.z + 0.095, e.x + 0.125)], RUBBER, RUBBER, TYRE)
    if lod: return P
    rod(P, 'motor', (e.x + 0.23, e.y + 0.02, e.z), (e.x + 0.33, e.y + 0.02, e.z), 0.085, METAL, METAL_L, 10)
    rod(P, 'base_motor', (b.x - 0.28, b.y - 0.05, b.z), (b.x - 0.16, b.y - 0.05, b.z), 0.095, METAL, METAL_L, 10)
    side = V(0, 0, 1)
    tube_path(P, 'hose', [tuple(b + side * 0.20), tuple(b.lerp(e, 0.30) + side * 0.255), tuple(b.lerp(e, 0.70) + side * 0.255), tuple(e + side * 0.19)], 0.018, RUBBER)
    c = b.lerp(e, 0.93)
    box(P, 'work_lamp', c.x - 0.06, c.x + 0.06, c.y + 0.24, c.y + 0.33, c.z - 0.05, c.z + 0.05, RUBBER)
    box(P, 'work_lens', c.x + 0.055, c.x + 0.07, c.y + 0.255, c.y + 0.315, c.z - 0.038, c.z + 0.038, LAMP)
    return P


def flap_part(lod):
    P = Part('Spout_Flap')
    x, y, z = FLAP
    rod(P, 'hinge', (x, y, z - 0.12), (x, y, z + 0.12), 0.018, METAL_L, METAL_L, 6)
    box(P, 'plate', x - 0.215, x - 0.01, y - 0.028, y - 0.006, z - 0.108, z + 0.108, SIGNAL)
    return P


def jack_part(lod):
    P = Part('Jack')
    x, y, z = JACK
    rod(P, 'pivot', (x - 0.05, y, z), (x + 0.055, y, z), 0.030, METAL_D, METAL_L, 6)
    rod(P, 'leg', (x, y + 0.05, z), (x, 0.045, z), 0.045, METAL_L, METAL_L, 6 if lod else 8)
    box(P, 'foot', x - 0.11, x + 0.11, 0.0, 0.05, z - 0.11, z + 0.11, METAL_D)
    return P


def wheel_part(nm, s, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=WHEEL['lug_h'], lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(hopper_part(lod)), PartSpec(load_part(lod), (0, YB + T, -1.25), parent=None if lod else 'Hopper'),
           PartSpec(floor_auger_part(lod), (0, FLOOR_AUG_Y, -1.05)), PartSpec(auger_part(lod), AUG_B),
           PartSpec(flap_part(lod), FLAP, parent=None if lod else 'Auger_Unload'), PartSpec(jack_part(lod), JACK)]
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P, c = wheel_part(nm, s, lod); out.append(PartSpec(P, c))
    return out


EMPTIES = [('Hitch_Front', None, V(0, *HF)), ('PTO_Front', None, V(0, *PTO_F)), ('Auger_Out', 'Auger_Unload', V(*OUT))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=6000)
print('== travel')
travel_check(m, 'Auger_Unload', (0, 1, 0), (-30, -75, -120, -150), ['Hopper', 'Wheel_L', 'Jack'], 'unfold')
travel_check(m, 'Spout_Flap', (0, 0, 1), (35, 75), ['Auger_Unload'], 'open')
travel_check(m, 'Jack', (1, 0, 0), (45, 90), ['Hopper'], 'stow')
ob = m['obs']['Auger_Unload']; ob.rotation_euler = Matrix.Rotation(math.radians(150), 3, to_blender(Vector((0, 1, 0))).normalized()).to_euler()
bpy.context.view_layer.update()
t = m['empties']['Auger_Out'].matrix_world.translation
print('  swept: unfolded Auger_Out (Unity)', [round(-t.x, 3), round(t.z, 3), round(-t.y, 3)])
ob.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
run_checks(m, ID)
