# IMP-05 DiscHarrow - rework 2026-12-03 (REWORK_LITE.md): disc gangs are their own spinning nodes, telescopic wing rams,
# parking leg. blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-05', PREFIX + 'DiscHarrow'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
G = load_geom(__file__)
STAND = (0.62, 1.75, 0.40)
RAM_Z = 0.28
RAM_BASE = (0.0, 0.97, RAM_Z)
RAM_TOP = (0.46, 0.99, RAM_Z)                                   # |x|, on the front wing arm in the folded pose
RAM_N, RAM_LEN = 3, 0.46

_disc = G.disc
GANGS = {}


def gang_disc(P, n, c, a, down=None):
    """collect every disc into the gang node it spins with: frame gangs Gang_<F|R>_<L|R>, wing gangs Gang_Wing_<L|R>_<F|R>"""
    g = int(n[4])
    if P.name == 'Frame':
        key, parent = f'Gang_{"FR"[g]}_{"L" if n[5:-1] == "-1" else "R"}', None
    else:
        key, parent = f'Gang_{P.name}_{"FR"[g]}', P.name
    part, parent, centres, axes = GANGS.setdefault(key, (Part(key), parent, [], []))
    _disc(part, n, c, a, down)
    if not fm.LOD: rod(part, f'hub_{n}', Vector(c) - Vector(a).normalized() * 0.05, Vector(c) + Vector(a).normalized() * 0.05, 0.075, METAL_D, METAL_L, 8)
    centres.append(Vector(c)); axes.append(Vector(a).normalized())


G.disc = gang_disc


def frame_extras(P, lod):
    box(P, 'ram_cross', -0.30, 0.30, 0.62, 0.72, RAM_Z - 0.06, RAM_Z + 0.06, METAL_D)
    box(P, 'ram_post', -0.09, 0.09, 0.70, 1.00, RAM_Z - 0.05, RAM_Z + 0.05, METAL)
    tail_lamps(P, 0.27, 0.69, G.REAR_END - 0.005, lod)
    box(P, 'stand_clevis', 0.18, STAND[2] - 0.06, STAND[0] - 0.045, STAND[0] + 0.045, STAND[1] - 0.045, STAND[1] + 0.045, METAL_D)
    if lod: return
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.06, 0.99, RAM_Z), (s * 0.16, 0.86, 0.90), (s * 0.10, 0.72, 1.60), (s * 0.04, 0.66, 2.20)], 0.017, RUBBER, 5)


def specs(lod):
    fm.set_lod(lod)
    GANGS.clear()
    frame = G.frame_part()
    hx, hy = G.HINGE
    wings = [G.wing_part(-1), G.wing_part(1)]
    frame_extras(frame, lod)
    for s, P, tag in ((-1, wings[0], 'L'), (1, wings[1], 'R')):
        box(P, 'ram_ear', s * (RAM_TOP[0] - 0.03), s * (RAM_TOP[0] + 0.05), RAM_TOP[1] - 0.05, RAM_TOP[1] + 0.05, RAM_Z - 0.045, RAM_Z + 0.045, METAL_D)
    parts = [(frame, (0, 0, 0)), (wings[0], (-hx, hy, 0.0)), (wings[1], (hx, hy, 0.0))] + G.wheel_parts()
    if lod:
        drop_small(frame, 0.12)
        for P in wings: drop_small(P, 0.12)
    out = [PartSpec(P, piv) for P, piv in parts]
    for key, (part, parent, centres, axes) in GANGS.items():
        mid = sum(centres, Vector()) / len(centres)
        ends = sorted(centres, key=lambda c: (c - mid).dot(axes[0]))
        rod(part, 'shaft', ends[0], ends[-1], 0.034, METAL_D, METAL_D, 5 if lod else 8)
        rename = key.replace('Gang_Wing_L', 'Gang_WingL').replace('Gang_Wing_R', 'Gang_WingR')
        part.name = rename
        out.append(PartSpec(part, tuple(mid), parent))
        if not lod: print(f'  gang {rename} pivot {[round(v, 3) for v in mid]} axis {[round(v, 4) for v in axes[0]]}')
    for s, tag in ((-1, 'L'), (1, 'R')):
        top = (s * RAM_TOP[0], RAM_TOP[1], RAM_TOP[2])
        for P, piv in telescope(RAM_BASE, top, RAM_N, RAM_LEN, 0.05, 0.03, lod):
            P.name = P.name.replace('Ram_', f'Ram_{tag}_'); out.append(PartSpec(P, piv))
    P, piv = jack_stand(STAND[0], STAND[1], STAND[2], lod); out.append(PartSpec(P, piv))
    return out


EMPTIES = [('Hitch_Front', None, V(0, *G.HITCH_F)), ('Ram_Base', None, V(*RAM_BASE)),
           ('Ram_Top_L', 'Wing_L', V(-RAM_TOP[0], RAM_TOP[1], RAM_Z)), ('Ram_Top_R', 'Wing_R', V(*RAM_TOP))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Wing_L', (0, 0, 1), (45, 90), ['Frame', 'Wheel_L'], 'unfold')
travel_check(m, 'Wing_R', (0, 0, 1), (-45, -90), ['Frame', 'Wheel_R'], 'unfold')
travel_check(m, 'Stand', (1, 0, 0), (-40, -82), ['Frame'], 'fold')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
