# IMP-03 Sprayer - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-03', PREFIX + 'Sprayer'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
STAND = (0.70, 2.00, 0.45)


def chassis_extras(P, lod):
    tail_lamps(P, 0.86, 0.84, G.REAR_END - 0.002, lod)
    # PTO pump on the drawbar with suction and pressure lines
    box(P, 'pump_base', -0.36, 0.36, 0.757, 0.826, 1.56, 1.88, METAL_D)
    rod(P, 'pump', (-0.19, 0.95, 1.72), (0.19, 0.95, 1.72), 0.15, METAL, METAL_D, 6 if lod else 10)
    box(P, 'valve_block', -0.17, 0.17, 1.06, 1.26, 1.60, 1.82, RED_D)
    tube_path(P, 'suction', [(-0.12, 1.00, 1.66), (-0.16, 1.14, 1.50), (-0.18, 1.28, 1.38)], 0.055, RUBBER, 5 if lod else 8)
    tube_path(P, 'pressure', [(0.15, 1.20, 1.66), (0.55, 1.22, 1.45), (0.66, 0.95, 0.70), (0.66, 0.95, -2.35), (0.35, 0.93, -2.78)], 0.035, RUBBER, 4 if lod else 6)
    # rinse water tank on the left side in front of the wheel
    tbox(P, 'rinse', -1.02, -0.66, 0.93, 1.36, 0.30, 0.90, 0.09, CREAM, CREAM, CREAM_D)
    box(P, 'rinse_shelf', -1.04, -0.58, 0.885, 0.94, 0.33, 0.87, METAL_D)
    box(P, 'stand_clevis', 0.22, STAND[2] - 0.06, STAND[0] - 0.045, STAND[0] + 0.045, STAND[1] - 0.045, STAND[1] + 0.045, METAL_D)
    if lod: return
    rod(P, 'pto_shaft', (0.0, 0.95, 1.86), (0.0, 0.95, 2.02), 0.04, METAL_L, METAL_L, 8)
    for i, x in enumerate((-0.10, 0.0, 0.10)):
        rod(P, f'tap{i}', (x, 1.22, 1.71), (x, 1.34, 1.71), 0.022, (RED, SIGNAL, LAMP)[i], METAL_L, 6)
    rod(P, 'gauge', (0.0, 1.18, 1.81), (0.0, 1.18, 1.86), 0.065, CREAM, METAL_D, 12)
    rod(P, 'rinse_cap', (-0.84, 1.34, 0.60), (-0.84, 1.41, 0.60), 0.07, SIGNAL, METAL_L, 8)
    for s in (-1, 1):
        box(P, f'flap{s}', s * 0.88, s * 1.22, 0.34, 0.80, -1.30, -1.265, RUBBER)
        box(P, f'flap_arm{s}', s * 0.55, s * 0.92, 0.76, 0.81, -1.31, -1.255, METAL_D)
    for k, z in enumerate((-1.45, 0.95)):
        box(P, f'tank_band_mark{k}', -0.14, 0.14, 1.04, 1.12, z - 0.02, z + 0.02, SIGNAL)


def boom_extras(P, s, lod):
    """spray line under the bottom rail with nozzle bodies and yellow tips"""
    x = s * G.BOOM_X; bz = G.BOOM_PIV[2]
    z0, z1 = bz + 0.28, G.BOOM_TIP - 0.32
    rod(P, 'spray_line', (x, G.BOOM_Y0 - 0.052, z0), (x, G.BOOM_Y0 - 0.052, z1), 0.024, RUBBER, METAL_D, 4 if lod else 6)
    n = 9
    for i in range(n):
        z = z0 + 0.08 + (z1 - z0 - 0.16) * i / (n - 1)
        if lod and i % 2: continue
        box(P, f'nozzle{i}', x - 0.028, x + 0.028, G.BOOM_Y0 - 0.15, G.BOOM_Y0 - 0.06, z - 0.028, z + 0.028, METAL_D)
        box(P, f'tip{i}', x - 0.018, x + 0.018, G.BOOM_Y0 - 0.19, G.BOOM_Y0 - 0.147, z - 0.018, z + 0.018, LAMP)
    if lod: return
    for k, z in enumerate((z0 + 0.5, (z0 + z1) / 2, z1 - 0.4)):
        box(P, f'clip{k}', x - 0.045, x + 0.045, G.BOOM_Y0 - 0.082, G.BOOM_Y0 - 0.02, z - 0.02, z + 0.02, METAL_L)


def specs(lod):
    fm.set_lod(lod)
    chassis = G.chassis_part(); chassis_extras(chassis, lod)
    bx, by, bz = G.BOOM_PIV
    booms = [G.boom_part(-1), G.boom_part(1)]
    for P, s in zip(booms, (-1, 1)): boom_extras(P, s, lod)
    parts = [(chassis, (0, 0, 0)), (booms[0], (-bx, by, bz)), (booms[1], (bx, by, bz))] + G.wheel_parts()
    if lod:
        drop_small(chassis, 0.13)
        for P in booms: drop_small(P, 0.05)
    out = [PartSpec(P, piv) for P, piv in parts]
    P, piv = jack_stand(STAND[0], STAND[1], STAND[2], lod); out.append(PartSpec(P, piv))
    return out


EMPTIES = [('Hitch_Front', None, V(0, *G.HITCH_F)), ('PTO_Front', None, V(0, *G.PTO_F))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Boom_L', (0, 1, 0), (-45, -90), ['Chassis', 'Wheel_L'], 'unfold')
travel_check(m, 'Boom_R', (0, 1, 0), (45, 90), ['Chassis', 'Wheel_R'], 'unfold')
travel_check(m, 'Stand', (1, 0, 0), (-40, -82), ['Chassis'], 'fold')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
