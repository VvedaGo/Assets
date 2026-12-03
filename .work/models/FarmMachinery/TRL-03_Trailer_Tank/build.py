# TRL-03 Trailer_Tank - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'TRL-03', PREFIX + 'Trailer_Tank'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
STAND = (0.67, 2.55, 0.42)                                   # parking leg pivot (y, z, x) beside the right drawbar arm
VALVE = (0.455, 1.38, -2.63)                                 # outlet lever pivot, axis X


def body_extras(P, lod):
    tail_lamps(P, 0.70, 0.79, -2.715, lod)
    # PTO pump on the front cross member, delivery pipe up into the front end cap
    tbox(P, 'pump_base', -0.24, 0.24, 0.93, 1.00, 1.96, 2.30, 0, METAL_D, METAL_D, METAL_D)
    rod(P, 'pump', (-0.17, 1.12, 2.14), (0.17, 1.12, 2.14), 0.145, METAL, METAL_D, 6 if lod else 10)
    tube_path(P, 'delivery', [(0.0, 1.20, 2.12), (0.0, 1.46, 2.10), (0.0, 1.60, 1.86)], 0.07, METAL_D, 5 if lod else 8)
    box(P, 'stand_clevis', 0.17, STAND[2] - 0.06, STAND[0] - 0.045, STAND[0] + 0.045, STAND[1] - 0.045, STAND[1] + 0.045, METAL_D)
    # suction hose stored along the left side on three cradles
    pts = [(-1.07, 1.30, -1.45), (-1.09, 1.27, -0.45), (-1.07, 1.30, 0.55), (-1.09, 1.27, 1.40), (-0.98, 1.42, 1.78)]
    tube_path(P, 'suction', pts, 0.068, RUBBER, 5 if lod else 8)
    for k, z in enumerate((-1.30, 0.10, 1.38)):
        box(P, f'cradle{k}', -1.13, -0.72, 1.17, 1.215, z - 0.04, z + 0.04, METAL_D)
    # spreader: elbow under the outlet and a fan plate
    tube_path(P, 'spread_pipe', [(0.30, 1.38, -2.74), (0.12, 1.20, -2.86), (0.0, 0.98, -2.88)], 0.062, METAL, 5 if lod else 8)
    P.loft('fan', [[V(-0.10, 0.99, -2.855), V(0.10, 0.99, -2.855), V(0.10, 0.99, -2.915), V(-0.10, 0.99, -2.915)],
                   [V(-0.36, 0.80, -2.93), V(0.36, 0.80, -2.93), V(0.36, 0.80, -2.99), V(-0.36, 0.80, -2.99)]], METAL_L, METAL_L, METAL_D)
    if lod: return
    rod(P, 'pump_pto', (0.0, 1.12, 2.26), (0.0, 1.12, 2.45), 0.045, METAL_L, METAL_L, 8)
    for s in (-1, 1):
        rod(P, f'pump_flange{s}', (s * 0.155, 1.12, 2.14), (s * 0.20, 1.12, 2.14), 0.10, METAL_L, METAL_D, 10)
        box(P, f'flap{s}', s * 0.82, s * 1.23, 0.36, 0.95, -2.47, -2.435, RUBBER)
    for k, p in enumerate((pts[0], pts[-1])):
        rod(P, f'coupling{k}', (p[0], p[1], p[2] - 0.06), (p[0], p[1], p[2] + 0.06), 0.088, SIGNAL, METAL_L, 8)
    # level gauge on the front end cap
    box(P, 'gauge_frame', 0.36, 0.46, 1.50, 2.18, 1.88, 1.965, METAL_D)
    box(P, 'gauge', 0.385, 0.435, 1.54, 2.14, 1.96, 1.978, LAMP)
    for k in range(4):
        box(P, f'tick{k}', 0.44, 0.50, 1.66 + 0.13 * k, 1.682 + 0.13 * k, 1.92, 1.972, METAL_L)
    box(P, 'plate', -0.19, 0.19, 0.57, 0.70, -2.675, -2.65, CREAM)
    box(P, 'plate_hanger', -0.03, 0.03, 0.68, 0.76, -2.67, -2.645, METAL_D)


def valve_lever(lod):
    P = Part('Valve')
    x, y, z = VALVE
    rod(P, 'spindle', (x - 0.05, y, z), (x + 0.035, y, z), 0.035, METAL_D, METAL_L, 6 if lod else 8)
    rod(P, 'lever', (x + 0.02, y - 0.02, z), (x + 0.02, y + 0.27, z), 0.018, RED, RED, 5 if lod else 6)
    rod(P, 'grip', (x + 0.02, y + 0.25, z - 0.06), (x + 0.02, y + 0.25, z + 0.06), 0.024, RUBBER, RUBBER, 5 if lod else 8)
    return P


def specs(lod):
    fm.set_lod(lod)
    parts = G.make_parts()
    by = {P.name: P for P, _, _ in parts}
    drop_named(by['Body'], ('valve_handle',))
    body_extras(by['Body'], lod)
    if lod:
        for n in ('Body', 'Hatch'): drop_small(by[n], 0.13)
    out = [PartSpec(P, piv, parent) for P, piv, parent in parts]
    out.append(PartSpec(valve_lever(lod), VALVE))
    P, piv = jack_stand(STAND[0], STAND[1], STAND[2], lod); out.append(PartSpec(P, piv))
    return out


fm.set_lod(0)
SHIFT = centre_shift([P for P, _, _ in G.make_parts()])
lod0, empties = shifted(specs(0), [(n, p, V(*pos)) for n, pos, p, _ in G.POINTS], SHIFT)
lod1, _ = shifted(specs(1), [], SHIFT)
m = assemble(NAME, lod0, lod1, empties)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Stand', (1, 0, 0), (-40, -82), ['Body'], 'fold')
travel_check(m, 'Hatch', (1, 0, 0), (-45, -95), ['Body'], 'open')
travel_check(m, 'Valve', (1, 0, 0), (-45, -90), ['Body'], 'open')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
