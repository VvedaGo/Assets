# IMP-07 HayRake (FMS_Mach_HayRake) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Rest = transport (arms up). Work = Arm_L +90 / Arm_R -90 deg about Z. Unlike the first version the rotors have no rest
# rotation: their spin axis is local X in transport and points straight up in work.
# Unchanged: arm hinges, wheel positions, Hitch_Front, PTO_Front, transport 2.92 x 3.38 x 4.61, work span about 6.66.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'IMP-07', PREFIX + 'HayRake'
HF = (0.55, 2.195)
PTO_F = (0.70, 2.345)
HX, HY, HZ = 0.80, 0.85, -0.805                  # arm hinge (|x|, y, z), axis Z
ARM_L, HUB_OUT = 1.50, 0.22
REACH, TILT = 1.03, 10.0
WHEEL = dict(d=0.80, w=0.28, x=0.95, y=0.40, z=-1.405, lugs=12)
JACK_PIV = (0.185, 0.545, 1.66)


def frame_part(lod):
    P = Part('Frame')
    for s in (-1, 1):
        box(P, f'rail{s}', s * 0.655, s * 0.795, 0.70, 0.86, -2.305, 0.695, METAL)
        box(P, f'wheel_post{s}', s * 0.665, s * 0.785, 0.40, 0.71, WHEEL['z'] - 0.07, WHEEL['z'] + 0.07, METAL_D)
        for z in (HZ - 0.135, HZ + 0.085):
            box(P, f'hinge_lug{s}_{z}', s * 0.72, s * 0.87, 0.78, 0.93, z, z + 0.05, METAL_D)
    for i, z in enumerate((-2.20, -1.20, -0.45, 0.56)):
        box(P, f'cross{i}', -0.67, 0.67, 0.715, 0.845, z, z + 0.12, METAL_D if i in (0, 3) else METAL)
    rod(P, 'axle', (-0.84, WHEEL['y'], WHEEL['z']), (0.84, WHEEL['y'], WHEEL['z']), 0.055, METAL_D, METAL_D, 6 if lod else 8)
    tbox(P, 'cover', -0.66, 0.66, 0.855, 1.05, -1.03, -0.58, 0.05, RED, RED_D, RED_D)
    tbox(P, 'gearbox', -0.40, 0.40, 1.04, 1.40, -1.025, -0.585, 0.09, RED, RED_D, RED_D)
    # drawbar
    hy, hz = HF
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.66, 0.775, 0.66), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.11, 0.11, 0.018),
              [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 1, 0))
    box(P, 'drawbar_cross', -0.34, 0.34, 0.63, 0.70, 1.22, 1.30, RED_D)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    rod(P, 'pto_stub', (0, 0.665, 1.785), (0, 0.665, 1.905), 0.042, METAL_D, METAL_L, 6 if lod else 10)
    rod(P, 'pto_guard', (0, 0.665, 1.685), (0, 0.665, 1.80), 0.072, SIGNAL, METAL_D, 6 if lod else 10)
    rod(P, 'pto_shaft', (0, 0.665, 1.70), (0, 1.10, -0.60), 0.030, METAL_D, METAL_D, 6)
    box(P, 'pto_rest', -0.025, 0.025, 0.575, 0.64, 1.745, 1.805, METAL_D)
    box(P, 'jack_mount', 0.03, JACK_PIV[0] - 0.03, JACK_PIV[1] - 0.035, JACK_PIV[1] + 0.035, JACK_PIV[2] - 0.04, JACK_PIV[2] + 0.04, METAL_D)
    tail_lamps(P, 0.52, 0.78, -2.291, lod)
    box(P, 'lamp_beam', -0.66, 0.66, 0.755, 0.81, -2.256, -2.215, METAL_D)
    if lod: return P
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.06, hy + 0.09, hz - 0.30), (s * 0.18, 0.72, 1.22), (s * 0.52, 0.90, 0.30), (s * 0.58, 0.97, -0.58)], 0.016, RUBBER)
        rod(P, f'accumulator{s}', (s * 0.50, 1.04, -0.92), (s * 0.50, 1.28, -0.92), 0.062, METAL_D, METAL, 10)
        rod(P, f'filler{s}', (s * 0.20, 1.38, -0.80), (s * 0.20, 1.45, -0.80), 0.045, METAL_L, METAL, 8)
        box(P, f'marker{s}', s * 0.66, s * 0.79, 0.855, 0.95, 0.58, 0.67, SIGNAL)
    zloft(P, 'triangle', [(-2.304, [(-0.17, 0.87), (0.17, 0.87), (0.0, 1.13)]), (-2.275, [(-0.17, 0.87), (0.17, 0.87), (0.0, 1.13)])], SIGNAL, SIGNAL, SIGNAL)
    box(P, 'triangle_post', -0.03, 0.03, 0.80, 0.89, -2.283, -2.248, METAL_D)
    return P


def arm_part(s, tag, lod):
    P = Part('Arm_' + tag)
    x, y = s * HX, HY
    rod(P, 'pin', (x, y, HZ - 0.165), (x, y, HZ + 0.165), 0.045, METAL_L, METAL_D, 6 if lod else 10)
    box(P, 'hinge_block', x - 0.085, x + 0.085, y - 0.075, y + 0.115, HZ - 0.078, HZ + 0.078, METAL_D)
    box(P, 'beam', x - 0.068, x + 0.068, y + 0.10, y + ARM_L + 0.02, HZ - 0.062, HZ + 0.062, METAL)
    box(P, 'head', x - 0.095, x + 0.095, y + ARM_L - 0.11, y + ARM_L + 0.11, HZ - 0.095, HZ + 0.095, RED)
    rod(P, 'spindle', (x + s * 0.07, y + ARM_L, HZ), (x + s * (HUB_OUT - 0.05), y + ARM_L, HZ), 0.065, METAL_D, METAL_D, 6 if lod else 10)
    if lod: return P
    sweep(P, 'gusset', V(x, y + 0.12, HZ + 0.10), V(x, y + 0.62, HZ + 0.07), chamf_rect(0.05, 0.07, 0.01), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
    box(P, 'reflector', x - s * 0.080, x - s * 0.064, y + 0.55, y + 0.80, HZ - 0.045, HZ + 0.045, SIGNAL)
    tube_path(P, 'hose', [(x - s * 0.075, y + 0.14, HZ + 0.035), (x - s * 0.09, y + 0.75, HZ + 0.075), (x - s * 0.085, y + 1.40, HZ + 0.075)], 0.014, RUBBER)
    return P


def rotor_part(s, tag, lod):
    P = Part('Rotor_' + tag)
    H = V(s * (HX + HUB_OUT), HY + ARM_L, HZ)
    N = V(s, 0, 0)
    seg = 8 if lod else 14
    rod(P, 'hub', H - N * 0.07, H + N * 0.085, 0.19, METAL_D, METAL, seg)
    rod(P, 'cap', H + N * 0.075, H + N * 0.155, 0.095, RED, RED_D, seg)
    if not lod: ring_wheel(P, 'cam_ring', H - N * 0.04, N, 0.235, 0.018, METAL_L, 14)
    c, sn = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    for k in range(12):
        t = 2 * math.pi * k / 12
        u = V(0, math.cos(t), math.sin(t)); q = V(0, -math.sin(t), math.cos(t))
        d = u * c + N * sn
        end = H + d * REACH
        rod(P, f'arm{k}', H + d * 0.13, end, 0.027, METAL_L, METAL_D, 4 if lod else 6)
        rod(P, f'head{k}', end - q * 0.085, end + q * 0.085, 0.030, RED, RED_D, 4 if lod else 6)
        for j, side in enumerate((-1, 1)):
            if lod and side > 0: continue
            root = end + q * (side * 0.068 if not lod else 0.0)
            knee = root + N * 0.15 - u * 0.004
            tip = root + N * 0.262 + u * 0.004 + q * (side * 0.022)
            if lod:
                wire(P, f'tine{k}_{j}', root, tip, 0.024, SIGNAL)
            else:
                wire(P, f'tine{k}_{j}a', root, knee, 0.015, SIGNAL)
                wire(P, f'tine{k}_{j}b', knee - (tip - knee).normalized() * 0.006, tip, 0.0135, SIGNAL)
    return P, tuple(H)


def jack_part(lod):
    """parking stand on the drawbar; swings up to the rear when hitched"""
    P = Part('Jack')
    x, y, z = JACK_PIV
    rod(P, 'pivot', (x - 0.05, y, z), (x + 0.05, y, z), 0.028, METAL_D, METAL_L, 6)
    rod(P, 'leg', (x, y + 0.04, z), (x, 0.045, z), 0.034, METAL_L, METAL_L, 6 if lod else 8)
    box(P, 'foot', x - 0.085, x + 0.085, 0.0, 0.05, z - 0.085, z + 0.085, METAL_D)
    return P


def wheel_part(nm, s, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=0.062, lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(frame_part(lod)), PartSpec(jack_part(lod), JACK_PIV)]
    for tag, s in (('L', -1), ('R', 1)):
        out.append(PartSpec(arm_part(s, tag, lod), (s * HX, HY, HZ)))
        P, piv = rotor_part(s, tag, lod); out.append(PartSpec(P, piv, parent=None if lod else 'Arm_' + tag))
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P, c = wheel_part(nm, s, lod); out.append(PartSpec(P, c))
    return out


m = assemble(NAME, specs(0), specs(1), [('Hitch_Front', None, V(0, *HF)), ('PTO_Front', None, V(0, *PTO_F))])
report(m, budget=5500)
print('== travel')
travel_check(m, 'Arm_L', (0, 0, 1), (30, 60, 90), ['Frame', 'Wheel_L', 'Jack'], 'work')
travel_check(m, 'Arm_R', (0, 0, 1), (-30, -60, -90), ['Frame', 'Wheel_R', 'Jack'], 'work')
travel_check(m, 'Jack', (1, 0, 0), (45, 90), ['Frame'], 'stow')
# work pose span and lowest tine
for p, a in (('Arm_L', 90), ('Arm_R', -90)):
    ob = m['obs'][p]; ob.rotation_euler = Matrix.Rotation(math.radians(-a), 3, to_blender(Vector((0, 0, 1))).normalized()).to_euler()
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for n in ('Rotor_L', 'Rotor_R') for o in [m['obs'][n]] for v in o.data.vertices]
print(f'  work span {max(p.x for p in pts) - min(p.x for p in pts):.3f} m, lowest tine {min(p.z for p in pts):.3f} m')
if os.environ.get('PACK_CHECK'):
    os.makedirs(os.environ['PACK_CHECK'], exist_ok=True)
    render(m, os.path.join(os.environ['PACK_CHECK'], ID + '_work.png'), REF_VIEW)
for p in ('Arm_L', 'Arm_R'): m['obs'][p].rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
run_checks(m, ID)
