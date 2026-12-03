# IMP-06 Cultivator - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-06', PREFIX + 'Cultivator'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
DEPTH = dict(d=0.44, w=0.14, x=1.28, y=0.22, z=0.82, lugs=10)


def frame_extras(P, lod):
    y0 = G.BEAM_Y[0]
    n = 0
    for z, xs in (() if lod else G.ROWS):
        for x in xs:                                         # coil of the spring tine under its clamp
            ring_wheel(P, f'coil{n}', (x, y0 - 0.058, z - 0.068), (1, 0, 0), 0.052, 0.017, METAL_L if n % 2 == 0 else METAL, 6 if lod else 10)
            if not lod: rod(P, f'coil_pin{n}', (x - 0.075, y0 - 0.058, z - 0.068), (x + 0.075, y0 - 0.058, z - 0.068), 0.02, METAL_D, METAL_L, 6)
            n += 1
    for s in (-1, 1):                                        # depth wheel forks and end marker boards
        sweep(P, f'depth_arm{s}', V(s * 1.40, 0.60, 0.44), V(s * 1.40, DEPTH['y'], DEPTH['z']), chamf_rect(0.07, 0.09, 0.012),
              [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
        rod(P, f'depth_axle{s}', (s * 1.22, DEPTH['y'], DEPTH['z']), (s * 1.43, DEPTH['y'], DEPTH['z']), 0.03, METAL_D, METAL_L, 6)
        box(P, f'board_post{s}', s * 1.405, s * 1.445, 0.66, 0.86, -0.54, -0.49, METAL_D)
        box(P, f'board{s}', s * 1.36, s * 1.495, 0.82, 1.02, -0.545, -0.505, SIGNAL)
        if lod: continue
        box(P, f'board_stripe{s}', s * 1.357, s * 1.498, 0.89, 0.945, -0.552, -0.5, CREAM)
        tube_path(P, f'depth_screw{s}', [(s * 1.40, 0.64, 0.50), (s * 1.40, 0.84, 0.66), (s * 1.40, 0.43, 0.67)], 0.018, METAL_L, 5)
    if lod: return
    # red depth-control cylinder on the mast and its hoses
    rod(P, 'cylinder', (0.0, 0.70, 0.46), (0.0, 1.02, 0.74), 0.05, RED, METAL_D, 10)
    rod(P, 'piston', (0.0, 0.96, 0.69), (0.0, 1.12, 0.83), 0.025, METAL_L, METAL_L, 8)


def depth_wheel(s, nm, lod):
    P = Part(nm); c = (s * DEPTH['x'], DEPTH['y'], DEPTH['z'])
    wheel(P, c, DEPTH['d'], DEPTH['w'], DEPTH['lugs'], outer=-s, lug_h=0.035, lod=lod)
    return P, c


def specs(lod):
    fm.set_lod(lod)
    parts = G.make_parts()
    by = {P.name: P for P, _, _ in parts}
    frame_extras(by['Frame'], lod)
    if lod: drop_small(by['Frame'], 0.10); drop_small(by['Roller'], 0.13)
    out = [PartSpec(P, piv, parent) for P, piv, parent in parts]
    for s, nm in ((-1, 'Wheel_L'), (1, 'Wheel_R')):
        P, c = depth_wheel(s, nm, lod); out.append(PartSpec(P, c))
    return out


fm.set_lod(0)
SHIFT = centre_shift([P for P, _, _ in G.make_parts()], getattr(G, 'CENTER_X', False))
lod0, empties = shifted(specs(0), [(n, p, V(*pos)) for n, pos, p, _ in G.POINTS], SHIFT)
lod1, _ = shifted(specs(1), [], SHIFT)
m = assemble(NAME, lod0, lod1, empties)
report(m, budget=7000)
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
