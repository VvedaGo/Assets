# IMP-04 Mower - mounted disc mower, rebuilt 2026-12-03 (REWORK_LITE.md): five spinning cutting discs, canvas guard, gearbox
# and drive line; the bar works at ground level and folds up 90 degrees for transport.
# blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
import fm_common as fm

ID, NAME = 'IMP-04', PREFIX + 'Mower'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'

PIN_Z, TOP, PTO_F = 0.70, (1.12, 0.49), (0.70, 0.70)       # series interface (CATALOG item 6)
HINGE = (0.72, 0.34, -0.12)                                # bar hinge, axis Z; rest = transport (bar up)
REAR_Z = -0.77
DISCS = [0.34 + 0.34 * i for i in range(5)]                # distance of each disc from the hinge along the bar
DISC_Y, DISC_Z, DISC_R = 0.165, -0.22, 0.15


def rest_pose(P):
    """bar parts are drawn in the working pose (u = x - hinge_x outward, y height) and turned up 90 degrees about the hinge"""
    hx, hy = HINGE[0], HINGE[1]
    for v in P.bm.verts:
        x, y = v.co.x, v.co.y
        v.co.x, v.co.y = hx - (y - hy), hy + (x - hx)


def W(u, y, z):
    return V(HINGE[0] - (y - HINGE[1]), HINGE[1] + u, z)


def frame_part(lod):
    P = Part('Frame')
    hx, hy, hz = HINGE
    linkage_frame(P, PIN_Z, TOP[0], TOP[1], cross_y=0.94)
    for s in (-1, 1):
        box(P, f'lug_beam{s}', s * 0.40, s * 0.50, 0.46, 0.56, REAR_Z + 0.10, PIN_Z - 0.09, METAL)
        sweep(P, f'mast_strut{s}', V(s * 0.08, TOP[0] - 0.07, TOP[1] - 0.05), V(s * 0.43, 0.54, -0.45), chamf_rect(0.075, 0.075, 0.012),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(1, 0, 0))
    box(P, 'rear_cross', -0.56, 0.56, 0.45, 0.57, REAR_Z, REAR_Z + 0.12, METAL)
    box(P, 'mid_cross', -0.494, 0.52, 0.47, 0.552, -0.20, -0.08, METAL)
    # outrigger down to the bar hinge
    sweep(P, 'outrigger', V(0.44, 0.52, -0.14), V(hx - 0.07, hy, hz - 0.02), chamf_rect(0.13, 0.15, 0.025),
          [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(0, 0, 1))
    for z in (hz - 0.17, hz + 0.13):
        box(P, f'hinge_cheek{z:+.2f}', hx - 0.12, hx + 0.045, hy - 0.075, hy + 0.075, z, z + 0.045, METAL_D)
    rod(P, 'hinge_pin', (hx, hy, hz - 0.19), (hx, hy, hz + 0.20), 0.032, METAL_L, METAL_D, 6 if lod else 8)
    # gearbox with PTO input, shaft down to the bar drive
    tbox(P, 'gearbox', -0.16, 0.20, 0.546, 0.84, -0.24, 0.12, 0.05, RED, RED_D, RED_D)
    rod(P, 'pto_in', (0.0, PTO_F[0], 0.11), (0.0, PTO_F[0], PTO_F[1]), 0.05, METAL_D, METAL_L, 6 if lod else 8)
    rod(P, 'drive', (0.18, 0.66, -0.10), (hx - 0.13, hy + 0.10, hz - 0.01), 0.045, METAL_L, METAL_D, 6 if lod else 8)
    # lift cylinder anchor and two parking legs
    box(P, 'ram_foot', 0.16, 0.43, 0.503, 0.558, -0.50, -0.40, METAL_D)
    for s in (-1, 1):
        box(P, f'leg{s}', s * 0.52, s * 0.575, 0.03, 0.55, -0.74, -0.68, METAL_D)
        box(P, f'foot{s}', s * 0.48, s * 0.62, 0.0, 0.045, -0.77, -0.64, METAL_D)
    if lod: return P
    rod(P, 'guard', (0.0, PTO_F[0], 0.116), (0.0, PTO_F[0], 0.40), 0.095, SIGNAL, METAL_D, 10)
    rod(P, 'filler', (0.07, 0.83, -0.06), (0.07, 0.90, -0.06), 0.035, METAL_L, METAL, 8)
    rod(P, 'drive_guard', (0.28, 0.62, -0.10), (0.52, 0.50, -0.115), 0.075, SIGNAL, METAL_D, 10)
    tail_lamps(P, 0.46, 0.66, REAR_Z + 0.03, lod)
    box(P, 'lamp_bar', -0.50, 0.50, 0.55, 0.62, REAR_Z + 0.03, REAR_Z + 0.09, METAL_D)
    tube_path(P, 'hose', [(0.22, 0.62, -0.46), (0.10, 0.90, -0.10), (0.02, 1.00, 0.40)], 0.016, RUBBER, 5)
    return P


def bar_part(lod):
    P = Part('Bar')
    hx, hy, hz = HINGE
    u0, u1 = 0.10, DISCS[-1] + 0.20
    def ub(n, a, b, y0, y1, z0, z1, slot, top=None):
        box(P, n, hx + a, hx + b, y0, y1, z0, z1, slot, top)
    rod(P, 'eye', (hx, hy, hz - 0.12), (hx, hy, hz + 0.12), 0.062, METAL_D, METAL, 6 if lod else 10)
    ub('neck', -0.02, 0.20, 0.16, hy + 0.03, hz - 0.10, hz + 0.10, METAL_D)
    ub('bed', u0, u1, 0.075, 0.135, -0.34, -0.06, METAL_D, METAL)
    ub('skid_in', u0 - 0.02, u0 + 0.12, 0.04, 0.10, -0.36, -0.04, METAL)
    tbox(P, 'skid_out', hx + u1 - 0.04, hx + u1 + 0.09, 0.04, 0.20, -0.38, -0.02, 0.04, METAL, METAL, METAL_D)
    # guard frame over the discs: spine, canvas hood with chamfered top, front curtain strips
    rod(P, 'spine', (hx + 0.08, 0.37, -0.05), (hx + u1 + 0.02, 0.37, -0.05), 0.034, METAL, METAL_D, 6 if lod else 8)
    ub('spine_post_in', 0.10, 0.16, 0.12, 0.38, -0.085, -0.025, METAL)
    ub('spine_post_out', u1 - 0.01, u1 + 0.05, 0.12, 0.38, -0.085, -0.025, METAL)
    tbox(P, 'hood', hx + 0.14, hx + u1 + 0.07, 0.335, 0.43, -0.47, 0.07, 0.07, RED, RED_D, RED_D, RED)
    n = 5 if lod else 11
    w = (u1 - 0.07) / n
    for i in range(n):
        a = 0.16 + w * i
        ub(f'curtain_f{i}', a + 0.006, a + w - 0.006, 0.215 + 0.012 * (i % 2), 0.34, 0.035, 0.062, SIGNAL if i % 2 == 0 else RUBBER)
        if i % 2 == 0 or lod:
            ub(f'curtain_r{i}', a + 0.006, a + w - 0.006, 0.22, 0.34, -0.462, -0.437, RUBBER)
    ub('swath_stick', u1 + 0.075, u1 + 0.10, 0.10, 0.16, -0.62, -0.22, METAL_L)
    if not lod:
        for i, u in enumerate(DISCS):
            rod(P, f'spindle{i}', (hx + u, 0.12, DISC_Z), (hx + u, DISC_Y - 0.01, DISC_Z), 0.038, METAL_L, METAL_L, 8)
        ub('lift_ear', 0.30, 0.40, 0.42, 0.50, -0.12, -0.04, METAL_D)
    rest_pose(P)
    return P


def disc_part(i, u, lod):
    P = Part(f'Disc_{i + 1}')
    hx = HINGE[0]
    c = (hx + u, DISC_Y, DISC_Z)
    disc_y(P, 'plate', c, DISC_R, 0.028, METAL, METAL_D, 6 if lod else 12)
    disc_y(P, 'cap', (c[0], DISC_Y + 0.03, DISC_Z), 0.058, 0.04, RED, RED_D, 6 if lod else 8)
    turn = math.pi / 5 * i
    for k in range(2):
        a = turn + math.pi * k
        x, z = c[0] + math.cos(a) * (DISC_R + 0.005), DISC_Z + math.sin(a) * (DISC_R + 0.005)
        box(P, f'knife{k}', x - 0.028, x + 0.028, DISC_Y - 0.012, DISC_Y + 0.012, z - 0.028, z + 0.028, SIGNAL)
    rest_pose(P)
    return P, tuple(W(u, DISC_Y, DISC_Z))


def specs(lod):
    fm.set_lod(lod)
    out = [PartSpec(frame_part(lod)), PartSpec(bar_part(lod), HINGE)]
    for i, u in enumerate(DISCS):
        P, piv = disc_part(i, u, lod); out.append(PartSpec(P, piv, None if lod else 'Bar'))
    return out


EMPTIES = [('Link3P_Front', None, V(0, 0.60, PIN_Z)), ('PTO_Front', None, V(0, *PTO_F))]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=7000)
print('== travel')
travel_check(m, 'Bar', (0, 0, 1), (-30, -60, -90), ['Frame'], 'lower')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
