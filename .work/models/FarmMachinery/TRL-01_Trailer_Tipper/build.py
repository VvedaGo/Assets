# TRL-01 Trailer_Tipper - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'TRL-01', PREFIX + 'Trailer_Tipper'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)

RAM_BASE, RAM_TOP = (0.0, 0.83, 2.35), (0.0, 1.17, 1.63)      # tipping ram anchors (design coordinates)
RAM_N, RAM_LEN = 5, 0.80
STAND = (0.64, 2.60, 0.34)                                     # parking leg pivot (y, z, x) beside the right drawbar arm


def chassis_extras(P, lod):
    tail_lamps(P, 0.74, 1.02, -2.815, lod)
    box(P, 'ram_saddle', -0.13, 0.13, 0.74, 0.86, 2.28, 2.42, METAL_D)
    box(P, 'stand_clevis', 0.19, STAND[2] - 0.06, STAND[0] - 0.045, STAND[0] + 0.045, STAND[1] - 0.045, STAND[1] + 0.045, METAL_D)
    if lod: return
    box(P, 'plate', -0.19, 0.19, 0.84, 0.975, -2.822, -2.80, CREAM)
    for s in (-1, 1):
        box(P, f'flap{s}', s * 0.80, s * 1.23, 0.36, 0.96, -2.57, -2.535, RUBBER)
        box(P, f'flap_bar{s}', s * 0.795, s * 1.236, 0.93, 0.985, -2.58, -2.525, METAL_D)
        for k, z in enumerate((0.60, -0.80, -2.20)):
            box(P, f'marker{s}_{k}', s * 0.635, s * 0.662, 0.99, 1.06, z - 0.05, z + 0.05, SIGNAL)
    # air and light hoses along the drawbar, bundled at the eye
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.10, 0.80, 2.36), (s * 0.12, 0.74, 2.90), (s * 0.05, 0.70, 3.18)], 0.016, RUBBER if s < 0 else SIGNAL, 5)


def bed_extras(P, lod):
    za, zb = G.BED_Z
    for s in (-1, 1):                                            # rolled top rail along both side walls
        rod(P, f'top_rail{s}', (s * 1.0, G.WALL_TOP + 0.032, za + 0.04), (s * 1.0, G.WALL_TOP + 0.032, zb - 0.02), 0.034, METAL, METAL_D, 5 if lod else 8)
        for k, z in enumerate((za + 0.10, -0.55, zb - 0.08)):
            box(P, f'rail_post{s}_{k}', s * 0.975, s * 1.025, G.WALL_TOP - 0.02, G.WALL_TOP + 0.05, z - 0.03, z + 0.03, METAL_D)
    if lod: return
    # ladder and a rolled cover on the headboard
    for s in (-1, 1):
        box(P, f'ladder_side{s}', s * 0.50 - 0.015, s * 0.50 + 0.015, 1.30, 2.62, 1.935, 1.965, METAL_L)
        for y in (1.40, 2.55):
            box(P, f'ladder_mount{s}{y}', s * 0.50 - 0.02, s * 0.50 + 0.02, y, y + 0.05, 1.89, 1.945, METAL_D)
    for i in range(5):
        y = 1.46 + 0.25 * i
        rod(P, f'rung{i}', (-0.50, y, 1.95), (0.50, y, 1.95), 0.016, METAL_L, METAL_L, 6)
    rod(P, 'tarp', (-0.86, G.HEAD_TOP + 0.075, 1.81), (0.86, G.HEAD_TOP + 0.075, 1.81), 0.082, CREAM_D, CREAM, 10)
    for s in (-1, 1):
        box(P, f'tarp_arm{s}', s * 0.70, s * 0.76, G.HEAD_TOP - 0.03, G.HEAD_TOP + 0.09, 1.77, 1.85, METAL_D)
    box(P, 'ram_ear', -0.11, 0.11, 1.135, 1.205, 1.56, 1.70, METAL_D)


def tailgate_extras(P, lod):
    box(P, 'chute_frame', -0.22, 0.22, 1.30, 1.66, -2.815, -2.782, METAL_D)
    box(P, 'chute_door', -0.17, 0.17, 1.35, 1.58, -2.835, -2.812, METAL_L)
    if lod: return
    rod(P, 'chute_handle', (-0.10, 1.62, -2.845), (0.10, 1.62, -2.845), 0.016, RED, RED, 6)
    for s in (-1, 1):
        box(P, f'handle_ear{s}', s * 0.075, s * 0.105, 1.57, 1.635, -2.848, -2.825, METAL_D)
        rod(P, f'chain{s}', (s * 0.82, 2.30, -2.815), (s * 0.82, 1.62, -2.80), 0.012, METAL_L, METAL_L, 5)


def specs(lod):
    fm.set_lod(lod)
    parts = G.make_parts()
    by = {P.name: P for P, _, _ in parts}
    drop_named(by['Chassis'], ('ram',))
    chassis_extras(by['Chassis'], lod); bed_extras(by['Bed'], lod); tailgate_extras(by['Tailgate'], lod)
    if lod:
        for n in ('Chassis', 'Bed', 'Tailgate'): drop_small(by[n], 0.13)
    out = [PartSpec(P, piv, parent) for P, piv, parent in parts]
    P, piv = jack_stand(STAND[0], STAND[1], STAND[2], lod); out.append(PartSpec(P, piv))
    out += [PartSpec(P, piv) for P, piv in telescope(RAM_BASE, RAM_TOP, RAM_N, RAM_LEN, 0.085, 0.045, lod)]
    return out


def points():
    return [(n, parent, V(*pos)) for n, pos, parent, _ in G.POINTS] + [('Ram_Base', None, V(*RAM_BASE)), ('Ram_Top', 'Bed', V(*RAM_TOP))]


fm.set_lod(0)
SHIFT = centre_shift([P for P, _, _ in G.make_parts()])
lod0, empties = shifted(specs(0), points(), SHIFT)
lod1, _ = shifted(specs(1), [], SHIFT)
m = assemble(NAME, lod0, lod1, empties)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Bed', (1, 0, 0), (-21, -42), ['Chassis', 'Wheel_RL', 'Wheel_RR'], 'tip')
travel_check(m, 'Stand', (1, 0, 0), (-40, -82), ['Chassis'], 'fold')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
