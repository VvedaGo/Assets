# ATT-02 FrontWeight - stacked ballast, rebuilt 2026-12-03 (REWORK_LITE.md): a carrier with five removable slabs, locking bar
# and tow clevis. blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'ATT-02', PREFIX + 'FrontWeight'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'

PIN_Y, LUG_X, PIN_Z = 0.60, 0.45, -0.30   # series interface: lugs X +-0.45, Y 0.60; Link3P_Rear at the rear
PLATES = (-0.348, -0.174, 0.0, 0.174, 0.348)
PW = 0.160


def carrier(lod):
    P = Part('Carrier')
    for s in (-1, 1):
        plate_x(P, f'lug{s}', s * LUG_X - 0.04, s * LUG_X + 0.04, PIN_Y, PIN_Z, 0.22, 0.14, 0.03, 0.035, METAL, METAL, METAL_D, 6 if lod else 8)
        box(P, f'lug_neck{s}', s * 0.415, s * 0.485, 0.52, 0.68, PIN_Z + 0.055, -0.14, METAL_D)
        box(P, f'side{s}', s * 0.438, s * 0.49, 0.174, 0.80, -0.175, -0.10, METAL_D)
        sweep(P, f'brace{s}', V(s * 0.40, 0.72, -0.15), V(s * 0.05, 1.02, -0.19), chamf_rect(0.08, 0.07, 0.012),
              [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 0, 1))
    box(P, 'back', -0.47, 0.47, 0.30, 0.76, -0.165, -0.112, METAL_D)
    box(P, 'shelf', -0.48, 0.48, 0.17, 0.222, -0.16, 0.27, METAL_D)
    box(P, 'shelf_lip', -0.48, 0.48, 0.20, 0.265, 0.255, 0.285, METAL)
    plate_x(P, 'top_bracket', -0.10, 0.10, 1.05, -0.215, 0.16, 0.13, 0.03, 0.032, METAL, METAL, METAL_D, 6 if lod else 8)
    box(P, 'mast', -0.045, 0.045, 0.74, 1.00, -0.195, -0.125, METAL)
    # tow clevis under the shelf
    for y in (0.225 - 0.12, 0.225 - 0.045):
        box(P, f'clevis{y:.3f}', -0.07, 0.07, y - 0.018, y + 0.018, 0.13, 0.36, METAL)
    box(P, 'clevis_back', -0.07, 0.07, 0.10, 0.185, 0.12, 0.17, METAL_D)
    rod(P, 'tow_pin', (0, 0.075, 0.315), (0, 0.215, 0.315), 0.022, METAL_L, RED, 6 if lod else 8)
    if lod: return P
    for s in (-1, 1):
        rod(P, f'pin{s}', (s * 0.40, PIN_Y, PIN_Z), (s * 0.515, PIN_Y, PIN_Z), 0.037, METAL_D, METAL_L, 8)
        box(P, f'lamp{s}', s * 0.488, s * 0.52, 0.66, 0.77, -0.17, -0.11, SIGNAL)
    return P


def plate(i, x, lod):
    P = Part(f'Plate_{i + 1}')
    y0, y1, z0, z1 = 0.221, 0.93, -0.114, 0.29
    def ring(y, zz1, c): return [V(x - PW / 2 + c, y, z0), V(x + PW / 2 - c, y, z0), V(x + PW / 2, y, z0 + c), V(x + PW / 2, y, zz1 - c),
                                 V(x + PW / 2 - c, y, zz1), V(x - PW / 2 + c, y, zz1), V(x - PW / 2, y, zz1 - c), V(x - PW / 2, y, z0 + c)]
    P.loft('slab', [ring(y0, z1 - 0.05, 0.014), ring(y0 + 0.08, z1, 0.022), ring(y1 - 0.16, z1, 0.022), ring(y1, z1 - 0.13, 0.014)],
           lambda j, k: RED if k in (3, 4, 5) else RED_D, RED_D, RED)
    if lod: return P
    tube_path(P, 'handle', [(x - 0.035, y1 - 0.012, 0.02), (x - 0.035, y1 + 0.05, 0.02), (x + 0.035, y1 + 0.05, 0.02), (x + 0.035, y1 - 0.012, 0.02)], 0.011, METAL_L, 5)
    box(P, 'band', x - PW / 2 + 0.018, x + PW / 2 - 0.018, 0.50, 0.545, z1 - 0.008, z1 + 0.009, CREAM)
    return P


def lock_bar(lod):
    P = Part('Lock_Bar')
    rod(P, 'bar', (-0.485, 0.80, 0.305), (0.485, 0.80, 0.305), 0.017, METAL_L, METAL_D, 5 if lod else 8)
    for s in (-1, 1):
        box(P, f'arm{s}', s * 0.438, s * 0.47, 0.785, 0.815, -0.12, 0.31, METAL)
    if not lod:
        rod(P, 'knob', (0.48, 0.80, 0.305), (0.52, 0.80, 0.305), 0.036, SIGNAL, METAL_L, 8)
    return P


def specs(lod):
    fm.set_lod(lod)
    out = [PartSpec(carrier(lod))]
    out += [PartSpec(plate(i, x, lod), (x, 0.221, 0.09)) for i, x in enumerate(PLATES)]
    out.append(PartSpec(lock_bar(lod), (0.0, 0.80, -0.11)))
    return out


EMPTIES = [('Link3P_Rear', None, V(0, PIN_Y, PIN_Z))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=2500)
print('== travel')
travel_check(m, 'Lock_Bar', (1, 0, 0), (-45, -90), ['Carrier'], 'open')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
