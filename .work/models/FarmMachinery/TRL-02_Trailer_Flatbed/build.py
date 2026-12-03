# TRL-02 Trailer_Flatbed - rework 2026-12-03 (REWORK_LITE.md). blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'TRL-02', PREFIX + 'Trailer_Flatbed'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
STAND = (0.74, 2.80, 0.55)                                   # parking leg pivot (y, z, x) beside the right drawbar arm


def bale_rack(name, z, top, lod):
    """tall ladder rack that stops a load sliding off; the rear one is a separate node so it can be removed"""
    P = Part(name)
    base = G.DECK_TOP - 0.02
    for s in (-1, 1):
        box(P, f'post{s}', s * 1.00, s * 1.07, base, top, z - 0.035, z + 0.035, METAL)
    for k, y in enumerate((top - 0.05, base + (top - base) * 0.62, base + (top - base) * 0.30)):
        if lod and k == 2: continue
        box(P, f'bar{k}', -1.035, 1.035, y - 0.028, y + 0.028, z - 0.022, z + 0.022, METAL_L)
    for i, x in enumerate((-0.52, 0.0, 0.52)):
        if lod and i != 1: continue
        box(P, f'upright{i}', x - 0.025, x + 0.025, base, top - 0.02, z - 0.017, z + 0.017, METAL_L)
    return P


def chassis_extras(P, lod):
    tail_lamps(P, 0.62, 1.00, -2.83, lod)
    box(P, 'lamp_bar', -0.80, 0.80, 0.985, 1.045, -2.835, -2.77, METAL_D)
    box(P, 'stand_clevis', 0.30, STAND[2] - 0.06, STAND[0] - 0.045, STAND[0] + 0.045, STAND[1] - 0.045, STAND[1] + 0.045, METAL_D)
    for s in (-1, 1):                                        # stake pockets along both aprons
        for k, z in enumerate((-2.20, -1.15, -0.10, 0.95, 1.85)):
            box(P, f'pocket{s}_{k}', s * 1.195, s * 1.262, 0.99, 1.115, z - 0.055, z + 0.055, METAL_D)
    if lod: return
    box(P, 'plate', -0.19, 0.19, 0.80, 0.93, -2.83, -2.805, CREAM)
    box(P, 'plate_hanger', -0.03, 0.03, 0.912, 1.00, -2.817, -2.787, METAL_D)
    for s in (-1, 1):
        box(P, f'flap{s}', s * 0.87, s * 1.22, 0.34, 0.83, -2.835, -2.80, RUBBER)
        box(P, f'toolbox{s}', s * 0.74, s * 1.10, 0.62, 0.92, 0.35, 1.05, RED_D)
        box(P, f'toolbox_lid{s}', s * 1.098, s * 1.118, 0.84, 0.87, 0.42, 0.98, METAL_L)
        box(P, f'toolbox_hanger{s}', s * 0.66, s * 0.807, 0.905, 0.99, 0.62, 0.78, METAL_D)
        tube_path(P, f'hose{s}', [(s * 0.12, 0.90, 2.72), (s * 0.12, 0.76, 3.10), (s * 0.05, 0.70, 3.36)], 0.016, RUBBER if s < 0 else SIGNAL, 5)


def crate(P, n, x, z, w, h, d, y, lod):
    box(P, f'{n}_body', x - w / 2, x + w / 2, y - 0.004, y + h, z - d / 2, z + d / 2, WOOD_M)
    if lod: return
    for k, dy in enumerate((0.05, h - 0.09)):
        box(P, f'{n}_band{k}', x - w / 2 - 0.014, x + w / 2 + 0.014, y + dy, y + dy + 0.05, z - d / 2 - 0.014, z + d / 2 + 0.014, WOOD_D)
    for s in (-1, 1):
        box(P, f'{n}_corner{s}', x + s * (w / 2 - 0.05), x + s * (w / 2 + 0.008), y + 0.003, y + h + 0.008, z - d / 2 - 0.007, z + d / 2 + 0.007, WOOD)


def sack(P, n, x, z, y, yaw, lod):
    c, s = math.cos(yaw), math.sin(yaw)
    def ring(h, w, d):
        return [V(x + c * px - s * pz, y + h, z + s * px + c * pz) for px, pz in chamf_rect(w, d, min(w, d) * 0.28)]
    P.loft(n, [ring(0, 0.46, 0.66), ring(0.09, 0.56, 0.76), ring(0.20, 0.50, 0.70), ring(0.27, 0.30, 0.52)], CREAM_D, CREAM_D, CREAM)


def barrel(P, n, x, z, y, lod):
    seg = 8 if lod else 12
    sweep(P, n, V(x, y - 0.003, z), V(x, y + 0.86, z), ngon(0.30, seg, math.pi / seg),
          [(0, 0.88, 0), (0.18, 1, 0), (0.82, 1, 0), (1, 0.88, 0)], RED, METAL_D, METAL, ref=(1, 0, 0))
    if lod: return
    for k, t in enumerate((0.19, 0.78)):
        sweep(P, f'{n}_hoop{k}', V(x, y + 0.86 * t, z), V(x, y + 0.86 * t + 0.05, z), ngon(0.314, seg, math.pi / seg),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL, METAL, ref=(1, 0, 0))


def cargo(lod):
    P = Part('Load_Cargo')
    y = G.DECK_TOP
    for i, (x, z, w, h, d) in enumerate(((-0.55, 1.45, 0.85, 0.70, 0.85), (0.50, 1.50, 0.80, 0.55, 0.75), (-0.60, 0.45, 0.70, 0.50, 0.90))):
        crate(P, f'crate{i}', x, z, w, h, d, y, lod)
    crate(P, 'crate_top', -0.52, 1.40, 0.55, 0.40, 0.55, y + 0.70, lod)
    n = 0
    for level, rows in ((0.0, ((-0.62, -0.75), (0.02, -0.75), (0.66, -0.75), (-0.62, 0.0 - 1.55), (0.02, -1.55), (0.66, -1.55))),
                        (0.262, ((-0.30, -0.78), (0.34, -0.74), (-0.28, -1.53), (0.36, -1.57)))):
        for x, z in rows:
            sack(P, f'sack{n}', x, z, y - 0.004 + level, 0.06 * ((n % 3) - 1), lod); n += 1
    for i, (x, z) in enumerate(((0.62, 0.55), (0.70, -0.10), (0.05, 0.22), (-0.55, -2.28), (0.12, -2.30), (0.76, -2.26))):
        barrel(P, f'barrel{i}', x, z, y, lod)
    return P


def specs(lod):
    fm.set_lod(lod)
    parts = G.make_parts()
    by = {P.name: P for P, _, _ in parts}
    chassis_extras(by['Chassis'], lod)
    if lod: drop_small(by['Chassis'], 0.13)
    out = [PartSpec(P, piv, parent) for P, piv, parent in parts]
    out.append(PartSpec(bale_rack('Rack_Front', G.DECK_Z[1] - 0.12, 2.40, lod)))
    out.append(PartSpec(bale_rack('Rack_Rear', G.DECK_Z[0] + 0.12, 2.05, lod)))
    out.append(PartSpec(cargo(lod)))
    P, piv = jack_stand(STAND[0], STAND[1], STAND[2], lod); out.append(PartSpec(P, piv))
    return out


fm.set_lod(0)
SHIFT = centre_shift([P for P, _, _ in G.make_parts()])
lod0, empties = shifted(specs(0), [(n, p, V(*pos)) for n, pos, p, _ in G.POINTS], SHIFT)
lod1, _ = shifted(specs(1), [], SHIFT)
m = assemble(NAME, lod0, lod1, empties)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Stand', (1, 0, 0), (-40, -82), ['Chassis'], 'fold')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
