# TRL-04 Trailer_Header (FMS_Mach_Trailer_Header) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged: Hitch_Front, Header_Rest (rotated 90 deg about Y), the three V saddles (pad tops Y 1.02), wheels.
# New: header latches, fold-out wide-load boards, parking stand, lamps, springs; LOD1.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'TRL-04', PREFIX + 'Trailer_Header'
HF = (0.55, 3.502)
WHEEL = dict(d=0.70, w=0.30, x=0.95, y=0.35, zf=1.642, zr=-3.058, lugs=12)
RX0, RX1, RY0, RY1 = 0.62, 0.78, 0.44, 0.60
ZA, ZB = -3.538, 2.142
PAD_TOP = 1.02
REST_Y, REST_Z = 0.921, -0.758
SADDLE_DZ = 2.20
LATCH_X, LATCH_Y, LATCH_Z = 1.070, 0.928, (-1.86, 0.34)
BOARD_PIV = (0.88, 0.70, -3.557)                 # |x|: hinge of the wide-load boards, axis Y
JACK = (0.19, 0.47, 2.78)


def chassis_part(lod):
    P = Part('Chassis')
    for s in (-1, 1):
        box(P, f'rail{s}', s * RX0, s * RX1, RY0, RY1, ZA, ZB, RED)
        box(P, f'guide{s}', s * 0.66, s * 0.74, 0.76, 0.82, ZA + 0.20, ZB - 0.30, METAL)
        for k in range(3):
            zp = ZA + 0.35 + (ZB - ZA - 0.80) * k / 2
            box(P, f'post{s}{k}', s * 0.67, s * 0.73, RY1 - 0.01, 0.765, zp - 0.03, zp + 0.03, METAL)
    box(P, 'front_beam', -0.79, 0.79, RY0 + 0.01, RY1 - 0.01, ZB - 0.14, ZB - 0.005, RED)
    box(P, 'rear_beam', -0.79, 0.79, RY0 + 0.01, RY1 - 0.01, ZA + 0.005, ZA + 0.14, RED)
    z0, z1 = ZA + 0.30, ZB - 0.30
    for i in range(10):
        zc = z0 + (z1 - z0) * i / 9
        box(P, f'deck_bar{i}', -0.79, 0.79, RY1 - 0.005, RY1 + 0.06, zc - 0.11, zc + 0.11, METAL)
    stand = [(-0.40, RY1 + 0.05), (0.40, RY1 + 0.05), (0.28, PAD_TOP - 0.09), (-0.28, PAD_TOP - 0.09)]
    pad = [(-0.98, PAD_TOP - 0.10), (0.98, PAD_TOP - 0.10), (0.98, PAD_TOP), (0.75, PAD_TOP), (0.30, PAD_TOP - 0.05),
           (-0.30, PAD_TOP - 0.05), (-0.75, PAD_TOP), (-0.98, PAD_TOP)]
    for i, dz in enumerate((-SADDLE_DZ, 0.0, SADDLE_DZ)):
        zc = REST_Z + dz
        zloft(P, f'stand{i}', [(zc - 0.13, stand), (zc + 0.13, stand)], RED_D, RED, RED)
        zloft(P, f'pad{i}', [(zc - 0.16, pad), (zc + 0.16, pad)], RUBBER, RUBBER, RUBBER)
        box(P, f'stand_foot{i}', -0.45, 0.45, RY1 + 0.059, RY1 + 0.071, zc - 0.15, zc + 0.15, RED_D)
        if lod: continue
        for s in (-1, 1):
            sweep(P, f'brace{i}{s}', V(s * 0.74, RY1 + 0.07, zc), V(s * 0.90, PAD_TOP - 0.09, zc), chamf_rect(0.07, 0.07, 0.012),
                  [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 0, 1))
            box(P, f'pad_cap{i}{s}', s * 0.935, s * 0.975, PAD_TOP - 0.085, PAD_TOP - 0.035, zc - 0.178, zc - 0.155, SIGNAL)
    wy = WHEEL['y']
    for z in (WHEEL['zf'], WHEEL['zr']):
        rod(P, f'axle{z:+.2f}', (-0.93, wy, z), (0.93, wy, z), 0.045, METAL_D, METAL_D, 6 if lod else 8)
        for s in (-1, 1):
            box(P, f'hanger{s}{z}', s * 0.64, s * 0.76, wy - 0.05, RY0 + 0.01, z - 0.06, z + 0.06, METAL_D)
            arch(P, f'mudguard{s}{z}', z, wy, 0.45, 0.05, s * 0.78, s * 1.10, (15, 65, 115, 165) if not lod else (15, 90, 165), RUBBER, RUBBER)
            box(P, f'mg_bracket{s}{z}', s * 0.70, s * 0.785, RY1 - 0.017, 0.80, z - 0.05, z + 0.05, METAL_D)
            if lod: continue
            for k in range(2):
                half = 0.26 - 0.09 * k
                box(P, f'leaf{s}{z}_{k}', s * 0.655, s * 0.745, wy + 0.045 + 0.022 * k, wy + 0.065 + 0.022 * k, z - half, z + half, METAL_L if k else METAL_D)
    box(P, 'bumper', -0.96, 0.96, RY0 + 0.02, RY1 - 0.02, ZA - 0.058, ZA + 0.02, METAL)
    tail_lamps(P, 0.62, 0.52, ZA - 0.061, lod)
    hy, hz = HF
    ym = (RY0 + RY1) / 2
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.70, ym, ZB - 0.07), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    zc = ZB + 0.45; f = (zc - ZB + 0.07) / (hz - 0.28 - ZB + 0.07); xc = 0.70 + (0.07 - 0.70) * f; yc = ym + (hy + 0.01 - ym) * f
    box(P, 'drawbar_cross', -xc, xc, yc - 0.06, yc + 0.06, zc - 0.06, zc + 0.06, METAL)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    box(P, 'jack_mount', 0.05, JACK[0] - 0.035, JACK[1] - 0.035, JACK[1] + 0.035, JACK[2] - 0.04, JACK[2] + 0.04, METAL_D)
    # latch brackets reach out from the rails between the wheels
    for s in (-1, 1):
        for i, z in enumerate(LATCH_Z):
            box(P, f'latch_arm{s}{i}', s * 0.775, s * 1.035, RY1 - 0.005, RY1 + 0.045, z - 0.14, z - 0.085, METAL_D)
            box(P, f'latch_post{s}{i}', s * 0.99, s * 1.045, RY1 + 0.03, LATCH_Y + 0.03, z - 0.14, z - 0.085, METAL_D)
        box(P, f'board_arm{s}', s * 0.78, s * 0.915, RY1 + 0.02, 0.665, ZA - 0.044, ZA + 0.05, METAL_D)
    if lod: return P
    tbox(P, 'toolbox', -0.22, 0.22, yc + 0.055, yc + 0.27, zc - 0.20, zc + 0.08, 0.03, RED, RED_D, RED_D, RED)
    for s in (-1, 1):
        for i, z in enumerate((-2.20, -0.20, 0.95)):
            box(P, f'marker{s}{i}', s * 0.775, s * 0.795, RY0 + 0.045, RY0 + 0.115, z - 0.06, z + 0.06, SIGNAL)
        box(P, f'mudflap{s}', s * 0.80, s * 1.08, 0.14, 0.464, WHEEL['zr'] - 0.505, WHEEL['zr'] - 0.475, RUBBER)
        tube_path(P, f'cable{s}', [(s * 0.03, hy + 0.08, hz - 0.30), (s * 0.28, yc + 0.08, zc + 0.14), (s * 0.55, RY1 - 0.01, ZB - 0.02)], 0.012, RUBBER)
    return P


def latch_part(s, tag, lod):
    """two swinging stops on one shaft; rest = open (hanging), 180 deg about Z = up beside the header"""
    P = Part('Latches_' + tag)
    x, y = s * LATCH_X, LATCH_Y
    rod(P, 'shaft', (x, y, LATCH_Z[0] - 0.12), (x, y, LATCH_Z[1] + 0.05), 0.016, METAL_L, METAL_L, 6)
    for i, z in enumerate(LATCH_Z):
        box(P, f'stop{i}', x - 0.014, x + 0.014, y - 0.205, y + 0.015, z - 0.055, z + 0.045, SIGNAL)
        if not lod: box(P, f'pad{i}', x - 0.022, x + 0.022, y - 0.225, y - 0.19, z - 0.065, z + 0.055, RUBBER)
    return P


def board_part(s, tag, lod):
    """wide-load warning board, stowed behind the bumper; swings out about Y"""
    P = Part('Board_' + tag)
    x, y, z = BOARD_PIV
    rod(P, 'hinge', (s * x, y - 0.085, z - 0.035), (s * x, y + 0.085, z - 0.035), 0.018, METAL_L, METAL_L, 6)
    xa, xb = x - 0.50, x - 0.012
    box(P, 'plate', s * xa, s * xb, y - 0.075, y + 0.075, z - 0.048, z - 0.026, CREAM)
    if lod: return P
    for k in range(3):
        x0 = xa + 0.035 + 0.155 * k
        zloft(P, f'stripe{k}', [(z - 0.056, [(s * x0, y - 0.07), (s * (x0 + 0.07), y - 0.07), (s * (x0 + 0.14), y + 0.07), (s * (x0 + 0.07), y + 0.07)]),
                               (z - 0.044, [(s * x0, y - 0.07), (s * (x0 + 0.07), y - 0.07), (s * (x0 + 0.14), y + 0.07), (s * (x0 + 0.07), y + 0.07)])], RED, RED, RED)
    return P


def jack_part(lod):
    P = Part('Jack')
    x, y, z = JACK
    rod(P, 'pivot', (x - 0.05, y, z), (x + 0.055, y, z), 0.028, METAL_D, METAL_L, 6)
    rod(P, 'leg', (x, y + 0.045, z), (x, 0.045, z), 0.036, METAL_L, METAL_L, 6 if lod else 8)
    box(P, 'foot', x - 0.09, x + 0.09, 0.0, 0.05, z - 0.09, z + 0.09, METAL_D)
    return P


def wheel_part(nm, s, z, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], z)
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=0.055, lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(chassis_part(lod)), PartSpec(jack_part(lod), JACK)]
    for tag, s in (('L', -1), ('R', 1)):
        out.append(PartSpec(latch_part(s, tag, lod), (s * LATCH_X, LATCH_Y, 0)))
        out.append(PartSpec(board_part(s, tag, lod), (s * BOARD_PIV[0], BOARD_PIV[1], BOARD_PIV[2] - 0.035)))
    for nm, s, z in (('Wheel_FL', -1, WHEEL['zf']), ('Wheel_FR', 1, WHEEL['zf']), ('Wheel_RL', -1, WHEEL['zr']), ('Wheel_RR', 1, WHEEL['zr'])):
        P, c = wheel_part(nm, s, z, lod); out.append(PartSpec(P, c))
    return out


m = assemble(NAME, specs(0), specs(1), [('Hitch_Front', None, V(0, *HF)), ('Header_Rest', None, V(0, REST_Y, REST_Z))])
# Header_Rest keeps the first version's rotation: +90 deg about Unity Y (the header lies lengthwise)
m['empties']['Header_Rest'].rotation_euler = Matrix.Rotation(math.radians(-90), 3, to_blender(Vector((0, 1, 0))).normalized()).to_euler()
bpy.context.view_layer.update()
report(m, budget=6000)
print('== travel')
travel_check(m, 'Latches_L', (0, 0, 1), (-90, -180), ['Chassis'], 'close')
travel_check(m, 'Latches_R', (0, 0, 1), (90, 180), ['Chassis'], 'close')
travel_check(m, 'Board_L', (0, 1, 0), (90, 180), ['Chassis'], 'deploy')
travel_check(m, 'Board_R', (0, 1, 0), (-90, -180), ['Chassis'], 'deploy')
travel_check(m, 'Jack', (1, 0, 0), (45, 90), ['Chassis'], 'stow')
run_checks(m, ID)
