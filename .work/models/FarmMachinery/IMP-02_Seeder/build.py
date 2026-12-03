# IMP-02 Seeder - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-02', PREFIX + 'Seeder'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
DISC = dict(r=0.15, y=0.17, z=0.285)                          # spinning coulter discs on one axle in front of the shoes


def open_hopper(P, lod):
    """the closed hopper of the first version becomes an open bin with seed in it, visible under the lid"""
    drop_named(P, ('hopper',))
    def ring(y, hx, hz): return [V(-hx, y, -hz), V(hx, y, -hz), V(hx, y, hz), V(-hx, y, hz)]
    rings = [ring(0.75, 1.25, 0.30), ring(1.29, 1.40, 0.45), ring(1.35, 1.37, 0.425), ring(1.35, 1.32, 0.375), ring(1.14, 1.27, 0.33)]
    side = lambda j, k: (RED if k in (0, 2) else RED_D) if j == 0 else (RED, RED, RED_D)[min(j - 1, 2)]
    P.loft('hopper', rings, side, RED_D, GRAIN)
    # heap of seed, crest along the bin
    P.loft('seed', [ring(1.136, 1.265, 0.325), ring(1.235, 1.00, 0.16), ring(1.27, 0.62, 0.05)], GRAIN, GRAIN, GRAIN)


def frame_extras(P, lod):
    open_hopper(P, lod)
    for i, x in enumerate(G.COULTER_X):                       # seed tube from the bin floor to each coulter
        tube_path(P, f'tube{i}', [(x, 0.775, 0.13), (x + 0.0, 0.62, 0.17), (x, 0.40, 0.035)], 0.024, RUBBER, 4 if lod else 6)
    for s in (-1, 1):                                         # disc axle arms
        sweep(P, f'disc_arm{s}', V(s * 1.15, 0.46, 0.05), V(s * 1.15, DISC['y'], DISC['z']), chamf_rect(0.05, 0.07, 0.008),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(1, 0, 0))
    # loading step behind the bin with a hand rail
    box(P, 'step', -1.05, 1.05, 0.585, 0.62, -0.69, -0.54, METAL_L)
    for x in (-0.95, 0.0, 0.95):
        box(P, f'step_arm{x}', x - 0.03, x + 0.03, 0.50, 0.60, -0.60, -0.50, METAL_D)
    for s in (-1, 1):
        box(P, f'lamp{s}', s * 1.20, s * 1.34, 0.68, 0.77, -0.675, -0.635, RED)
        box(P, f'lamp_post{s}', s * 1.24, s * 1.30, 0.623, 0.70, -0.66, -0.625, METAL_D)
        if lod: continue
        box(P, f'lamp_turn{s}', s * 1.337, s * 1.40, 0.68, 0.77, -0.67, -0.64, SIGNAL)
    if lod: return
    tube_path(P, 'rail', [(-0.98, 0.60, -0.675), (-0.98, 0.82, -0.675), (0.98, 0.82, -0.675), (0.98, 0.60, -0.675)], 0.017, METAL_L, 6)
    box(P, 'scale', -0.16, 0.16, 0.86, 1.04, 0.395, 0.425, CREAM)
    box(P, 'scale_mark', -0.12, 0.12, 0.94, 0.96, 0.40, 0.432, METAL_D)


def disc_row(lod):
    P = Part('Disc_Row')
    y, z, r = DISC['y'], DISC['z'], DISC['r']
    rod(P, 'axle', (-1.215, y, z), (1.215, y, z), 0.022, METAL_D, METAL_L, 5 if lod else 8)
    seg = 8 if lod else 12
    for i, x in enumerate(G.COULTER_X):
        xx = x + 0.07
        sweep(P, f'disc{i}', V(xx - 0.011, y, z), V(xx + 0.011, y, z), ngon(r, seg, math.pi / seg),
              [(0, 0.93, 0), (0.5, 1, 0), (1, 0.93, 0)], METAL_L, METAL_L, METAL_L, ref=(0, 1, 0))
        if not lod:
            rod(P, f'boss{i}', (xx - 0.03, y, z), (xx + 0.03, y, z), 0.045, METAL_D, METAL_D, 8)
    return P, (0.0, y, z)


def specs(lod):
    fm.set_lod(lod)
    frame = G.frame_part(); frame_extras(frame, lod)
    lid = G.lid_part()
    mx, my, mz = G.MARKER
    parts = [(frame, (0, 0, 0)), (lid, (0,) + G.LID_PIV), (G.marker_part(-1), (-mx, my, mz)), (G.marker_part(1), (mx, my, mz))]
    parts += G.wheel_parts()
    if lod:
        drop_small(frame, 0.09); drop_small(lid, 0.13)
    out = [PartSpec(P, piv) for P, piv in parts]
    P, piv = disc_row(lod); out.append(PartSpec(P, piv))
    return out


EMPTIES = [('Link3P_Front', None, V(0, 0.60, G.PIN_Z))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Lid', (1, 0, 0), (-35, -75), ['Frame'], 'open')
travel_check(m, 'Marker_L', (0, 0, 1), (45, 90, 115), ['Frame', 'Wheel_L'], 'unfold')
travel_check(m, 'Marker_R', (0, 0, 1), (-45, -90, -115), ['Frame', 'Wheel_R'], 'unfold')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
