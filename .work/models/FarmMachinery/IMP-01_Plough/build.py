# IMP-01 Plough - reversible 4-furrow mounted plough, rebuilt 2026-12-03 (REWORK_LITE.md). The beam with two sets of
# mouldboards turns 180 degrees about the headstock axis; the upper bodies are the mirror image of the lower ones, so the
# furrow is thrown to the other side after the turn. blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-01', PREFIX + 'Plough'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'

LUG_Z, TOP = 1.70, (1.30, 1.45)          # Link3P_Front (0, 0.60, 1.70); top-link bracket (y, z) - series interface
AXIS_Y = 0.80                            # turnover axis (along Z)
PIVOT_Z = 1.26
BEAM_A, BEAM_B = (-0.42, 1.00), (0.40, -1.55)       # beam centre line in plan (x, z)
STATIONS = (0.66, 0.02, -0.62, -1.26)
GAUGE = dict(d=0.56, w=0.18, x=0.66, y=0.28, z=-1.60, lugs=10)


def beam_x(z):
    return BEAM_A[0] + (BEAM_B[0] - BEAM_A[0]) * (BEAM_A[1] - z) / (BEAM_A[1] - BEAM_B[1])


def headstock(lod):
    P = Part('Frame')
    linkage_frame(P, LUG_Z, TOP[0], TOP[1], cross_y=0.80)
    for s in (-1, 1):
        sweep(P, f'lug_beam{s}', V(s * 0.45, 0.52, 1.62), V(s * 0.10, 0.74, 1.50), chamf_rect(0.09, 0.09, 0.016),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    # turnover housing on the axis, hung on the mast cross bar
    rod(P, 'housing', (0, AXIS_Y, PIVOT_Z + 0.005), (0, AXIS_Y, 1.53), 0.15, RED, METAL_D, 8 if lod else 12)
    box(P, 'housing_web', -0.07, 0.07, 0.74, 0.90, 1.48, 1.60, RED_D)
    if lod: return P
    for k, z in enumerate((1.30, 1.47)):
        rod(P, f'ring{k}', (0, AXIS_Y, z), (0, AXIS_Y, z + 0.035), 0.168, METAL_D, METAL, 12)
    # turnover cylinder and hoses
    rod(P, 'cylinder', (0.10, 1.10, 1.44), (0.20, 0.86, 1.38), 0.04, METAL_L, METAL_D, 8)
    rod(P, 'cylinder_eye', (0.075, 1.115, 1.455), (0.115, 1.095, 1.455), 0.05, METAL_D, METAL_D, 8)
    tube_path(P, 'hose', [(0.11, 1.10, 1.44), (0.03, 1.20, 1.54), (-0.05, 1.12, 1.62)], 0.016, RUBBER, 5)
    for s in (-1, 1):
        rod(P, f'pin{s}', (s * 0.40, 0.60, LUG_Z), (s * 0.515, 0.60, LUG_Z), 0.037, METAL_D, METAL_L, 8)
    return P


def body(P, i, z, lod):
    """one lower body: leg from the beam, twisted mouldboard, share, landside; throws the soil towards +x"""
    x = beam_x(z)
    box(P, f'leg{i}', x - 0.036, x + 0.036, 0.22, AXIS_Y - 0.02, z - 0.05, z + 0.055, METAL_D)
    n = Vector((0.72, 0.0, 0.69)).normalized(); th = 0.028
    stations = [((x - 0.05, 0.035, z + 0.24), (x - 0.025, 0.17, z + 0.215)),
                ((x + 0.03, 0.040, z + 0.07), (x + 0.075, 0.33, z + 0.035)),
                ((x + 0.12, 0.065, z - 0.11), (x + 0.215, 0.43, z - 0.17)),
                ((x + 0.215, 0.115, z - 0.28), (x + 0.345, 0.45, z - 0.35))]
    if lod: stations = [stations[0], stations[2], stations[3]]
    rings = [[Vector(b), Vector(t), Vector(t) - n * th, Vector(b) - n * th] for b, t in stations]
    P.loft(f'board{i}', rings, lambda j, k: METAL_L if k == 0 else METAL, METAL, METAL)
    # share: pointed blade along the ground ahead of the board
    P.loft(f'share{i}', [[V(x - 0.085, 0.004, z + 0.335), V(x - 0.06, 0.012, z + 0.35), V(x - 0.058, 0.024, z + 0.335), V(x - 0.083, 0.018, z + 0.32)],
                         [V(x - 0.10, 0.0, z + 0.14), V(x + 0.06, 0.012, z + 0.17), V(x + 0.06, 0.07, z + 0.15), V(x - 0.095, 0.075, z + 0.125)],
                         [V(x - 0.06, 0.02, z - 0.02), V(x + 0.10, 0.035, z - 0.04), V(x + 0.095, 0.075, z - 0.055), V(x - 0.055, 0.07, z - 0.04)]],
           METAL_D, METAL_D, METAL_D)
    box(P, f'landside{i}', x - 0.095, x - 0.055, 0.03, 0.19, z - 0.26, z + 0.20, METAL_D)
    box(P, f'frog{i}', x - 0.06, x + 0.05, 0.10, 0.30, z - 0.065, z + 0.075, METAL)
    # disc coulter ahead of the share on a bent arm
    if not lod:
        tube_path(P, f'coulter_arm{i}', [(x - 0.02, AXIS_Y - 0.01, z + 0.30), (x - 0.12, 0.52, z + 0.34), (x - 0.12, 0.23, z + 0.43)], 0.022, METAL, 6)
    else:
        box(P, f'coulter_arm{i}', x - 0.14, x - 0.02, 0.22, AXIS_Y - 0.008, z + 0.36, z + 0.40, METAL)
    disc_x(P, f'coulter{i}', (x - 0.145, 0.215, z + 0.43), 0.17, 0.016, METAL_L, METAL, 8 if lod else 14)
    if not lod:
        rod(P, f'coulter_hub{i}', (x - 0.18, 0.215, z + 0.43), (x - 0.10, 0.215, z + 0.43), 0.036, RED, METAL_D, 8)


def mirrored_up(P, make):
    """add the components built by make(temp) mirrored about the turnover axis height"""
    T = Part('tmp'); make(T)
    for nm, faces, _ in T.comp:
        vmap, out = {}, []
        for f in faces:
            vs = []
            for v in f.verts:
                if v not in vmap: vmap[v] = P.bm.verts.new((v.co.x, 2 * AXIS_Y - v.co.y, v.co.z))
                vs.append(vmap[v])
            out.append(P.face(list(reversed(vs)), f[T.slot]))
        P.comp.append((nm + '_up', out, False))
    T.bm.free()


def beam_part(lod):
    P = Part('Beam_Rotate')
    rod(P, 'shaft', (0, AXIS_Y, 1.14), (0, AXIS_Y, PIVOT_Z + 0.03), 0.092, METAL_L, METAL_D, 8 if lod else 12)
    sweep(P, 'neck', V(0.03, AXIS_Y, 1.18), V(BEAM_A[0] - 0.02, AXIS_Y, BEAM_A[1] - 0.02), chamf_rect(0.13, 0.15, 0.025),
          [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 1, 0))
    a, b = V(BEAM_A[0], AXIS_Y, BEAM_A[1]), V(BEAM_B[0], AXIS_Y, BEAM_B[1])
    d = (b - a).normalized()
    sweep(P, 'beam', a - d * 0.06, b + d * 0.10, chamf_rect(0.15, 0.13, 0.025), [(0, 1, 0), (1, 1, 0)],
          lambda j, k: RED if k in (3, 4, 5) else RED_D, RED_D, RED_D, ref=(0, 1, 0))
    for i, z in enumerate(STATIONS):
        x = beam_x(z)
        box(P, f'clamp{i}', x - 0.085, x + 0.085, AXIS_Y - 0.092, AXIS_Y + 0.092, z - 0.065, z + 0.07, METAL)
        body(P, i, z, lod)
        mirrored_up(P, lambda T, i=i, z=z: body(T, i, z, lod))
    # gauge wheel carrier at the rear, one wheel below and one above (the one below works)
    zc = GAUGE['z']; xe = beam_x(BEAM_B[1])
    sweep(P, 'gauge_arm', V(xe - 0.05, AXIS_Y, BEAM_B[1] + 0.07), V(GAUGE['x'] - 0.17, AXIS_Y, zc), chamf_rect(0.08, 0.09, 0.012),
          [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    box(P, 'gauge_post', GAUGE['x'] - 0.19, GAUGE['x'] - 0.125, GAUGE['y'], 2 * AXIS_Y - GAUGE['y'], zc - 0.04, zc + 0.04, METAL)
    for tag, y in (('low', GAUGE['y']), ('up', 2 * AXIS_Y - GAUGE['y'])):
        rod(P, f'gauge_axle_{tag}', (GAUGE['x'] - 0.15, y, zc), (GAUGE['x'] + 0.02, y, zc), 0.03, METAL_D, METAL_L, 6)
    return P


def gauge_wheel(name, y, lod):
    P = Part(name); c = (GAUGE['x'], y, GAUGE['z'])
    wheel(P, c, GAUGE['d'], GAUGE['w'], GAUGE['lugs'], outer=1, lug_h=0.045, lod=lod)
    return P, c


def specs(lod):
    fm.set_lod(lod)
    out = [PartSpec(headstock(lod)), PartSpec(beam_part(lod), (0, AXIS_Y, PIVOT_Z))]
    for name, y in (('Wheel_Gauge', GAUGE['y']), ('Wheel_Gauge_Up', 2 * AXIS_Y - GAUGE['y'])):
        P, c = gauge_wheel(name, y, lod); out.append(PartSpec(P, c, 'Beam_Rotate'))
    return out


EMPTIES = [('Link3P_Front', None, V(0, 0.60, LUG_Z))]
low = specs(1)
for s in low: s.parent = None
m = assemble(NAME, specs(0), low, EMPTIES)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Beam_Rotate', (0, 0, 1), (30, 60, 90, 120, 150, 180), ['Frame'], 'turnover')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
