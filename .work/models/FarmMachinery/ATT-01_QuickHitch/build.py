# ATT-01 QuickHitch - triangle quick coupler, rebuilt 2026-12-03 (REWORK_LITE.md): hooks, spring latches that open,
# release lever, safety pins. blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'ATT-01', PREFIX + 'QuickHitch'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'

PIN_Y, LUG_X = 0.60, 0.45                 # series interface: lower pins X +-0.45, Y 0.60
ZF, ZR = 0.15, -0.15                      # Link3P_Front (tractor side) / Link3P_Rear (implement side)
LATCH = (0.80, -0.105)                    # latch pivot (y, z), axis X
LEVER = (0.84, 0.015)                     # release lever pivot (y, z), axis X


def frame_part(lod):
    P = Part('Frame')
    apex = V(0, 1.30, -0.04)
    for s in (-1, 1):
        sweep(P, f'leg{s}', V(s * 0.46, 0.55, -0.04), V(s * 0.055, 1.29, -0.04), chamf_rect(0.115, 0.085, 0.016),
              [(0, 1, 0), (1, 1, 0)], lambda j, k: RED if k in (1, 5) else RED_D, RED_D, RED_D, ref=(0, 0, 1))
        box(P, f'cheek{s}', s * 0.395, s * 0.425, 0.49, 0.75, -0.12, 0.19, METAL_D)
        box(P, f'cheek_outer{s}', s * 0.505, s * 0.535, 0.49, 0.75, -0.12, 0.19, METAL_D)
        box(P, f'cheek_floor{s}', s * 0.40, s * 0.53, 0.47, 0.525, -0.19, 0.10, METAL_D)
        # rear hook: open upwards, takes the implement pin from below
        box(P, f'hook_lip{s}', s * 0.405, s * 0.525, 0.50, 0.645, -0.205, -0.182, METAL)
        rod(P, f'front_pin{s}', (s * 0.375, PIN_Y, ZF), (s * 0.555, PIN_Y, ZF), 0.031, METAL_L, METAL_D, 6 if lod else 10)
    box(P, 'low_bar', -0.43, 0.43, 0.545, 0.645, -0.075, -0.005, RED)
    box(P, 'mid_bar', -0.25, 0.25, 0.92, 0.99, -0.07, -0.01, RED)
    tbox(P, 'apex_block', -0.10, 0.10, 1.20, 1.37, -0.115, 0.055, 0.04, METAL, METAL, METAL_D)
    box(P, 'top_hook_floor', -0.065, 0.065, 1.235, 1.265, -0.205, -0.11, METAL_D)
    box(P, 'top_hook_lip', -0.065, 0.065, 1.255, 1.33, -0.215, -0.19, METAL_D)
    plate_x(P, 'top_eye', -0.045, 0.045, 1.35, 0.075, 0.13, 0.11, 0.025, 0.03, METAL, METAL, METAL_D, 6 if lod else 8)
    for s in (-1, 1):
        box(P, f'latch_ear{s}', s * 0.355, s * 0.385, LATCH[0] - 0.05, LATCH[0] + 0.05, LATCH[1] - 0.035, -0.02, METAL_D)
    if lod: return P
    rod(P, 'lever_boss', (-0.30, LEVER[0], LEVER[1]), (-0.20, LEVER[0], LEVER[1]), 0.034, METAL_D, METAL, 8)
    box(P, 'lever_ear', -0.265, -0.235, 0.78, 0.855, -0.045, LEVER[1] + 0.01, METAL_D)
    for s in (-1, 1):
        ring_wheel(P, f'ring{s}', (s * 0.556, PIN_Y - 0.045, ZF), (1, 0, 0), 0.038, 0.008, SIGNAL, 10)
        for k, y in enumerate((0.70, 0.545)):
            rod(P, f'bolt{s}_{k}', (s * 0.53, y, 0.02), (s * 0.55, y, 0.02), 0.022, METAL_L, METAL_L, 6)
    box(P, 'decal', -0.11, 0.11, 0.935, 0.975, -0.012, 0.0, CREAM)
    return P


def latch_part(s, tag, lod):
    P = Part('Latch_' + tag)
    y, z = LATCH
    x0, x1 = s * 0.42, s * 0.50
    rod(P, 'axle', (s * 0.36, y, z), (s * 0.51, y, z), 0.022, METAL_L, METAL_D, 5 if lod else 8)
    box(P, 'tongue', x0, x1, y - 0.14, y + 0.02, z - 0.075, z - 0.045, SIGNAL)
    box(P, 'tongue_root', x0, x1, y - 0.025, y + 0.025, z - 0.065, z + 0.012, SIGNAL)
    box(P, 'tooth', x0, x1, y - 0.145, y - 0.11, z - 0.105, z - 0.07, METAL_D)
    return P, (s * 0.46, y, z)


def lever_part(lod):
    P = Part('Lever')
    y, z = LEVER
    rod(P, 'axle', (-0.31, y, z), (-0.19, y, z), 0.019, METAL_L, METAL_D, 5 if lod else 8)
    rod(P, 'shaft', (-0.30, y, z), (-0.34, 1.20, 0.10), 0.017, METAL_L, METAL_L, 5 if lod else 8)
    rod(P, 'grip', (-0.338, 1.17, 0.093), (-0.348, 1.30, 0.12), 0.031, RED, RUBBER, 5 if lod else 10)
    return P, (-0.25, y, z)


def specs(lod):
    fm.set_lod(lod)
    out = [PartSpec(frame_part(lod))]
    for s, tag in ((-1, 'L'), (1, 'R')):
        P, piv = latch_part(s, tag, lod); out.append(PartSpec(P, piv))
    P, piv = lever_part(lod); out.append(PartSpec(P, piv))
    return out


EMPTIES = [('Link3P_Front', None, V(0, PIN_Y, ZF)), ('Link3P_Rear', None, V(0, PIN_Y, ZR))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=2000)
print('== travel')
travel_check(m, 'Latch_L', (1, 0, 0), (-18, -36), ['Frame'], 'open')
travel_check(m, 'Lever', (1, 0, 0), (-20, -35), ['Frame'], 'pull')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
