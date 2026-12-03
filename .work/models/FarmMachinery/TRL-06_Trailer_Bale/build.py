# TRL-06 Trailer_Bale (FMS_Mach_Trailer_Bale) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged: Hitch_Front, Hitch_Rear, wheels, bbox 2.52 x 2.30 x 8.99. New: folding end racks, side stakes, parking
# stand, strap winch and a bale load (Load_Bales, switched off in the base prefab).
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'TRL-06', PREFIX + 'Trailer_Bale'
HF = (0.55, 4.385)
HR = (0.55, -4.425)
WHEEL = dict(d=0.90, w=0.40, x=1.06, y=0.45, zf=1.635, zr=-3.165, lugs=12)
DECK_X, DECK_TOP = 1.20, 1.035
DZ0, DZ1 = -4.265, 2.935
RAIL = (0.62, 0.80, 0.79, 0.97)                  # x0, x1, y0, y1
RACK_Y = 1.102
RACK_F, RACK_R = 2.885, -4.185                   # rack centre planes
STAKE_X = 1.198
JACK = (0.19, 0.60, 3.60)
BALE_R, BALE_W = 0.655, 1.38


def chassis_part(lod):
    P = Part('Chassis')
    x0, x1, y0, y1 = RAIL
    for s in (-1, 1):
        box(P, f'rail{s}', s * x0, s * x1, y0, y1, DZ0 - 0.08, DZ1 + 0.12, RED)
        box(P, f'apron{s}', s * 1.14, s * DECK_X, y1 - 0.003, DECK_TOP - 0.015, DZ0, DZ1, RED)
        box(P, f'strip{s}', s * 1.13, s * (DECK_X + 0.008), DECK_TOP - 0.016, DECK_TOP + 0.015, DZ0 - 0.005, DZ1 - 0.005, METAL)
    for i, zc in enumerate((2.685, 1.035, -0.665, -2.365, -4.245)):
        box(P, f'cross{i}', -0.63, 0.63, y0 + 0.02, y1 - 0.015, zc - 0.08, zc + 0.08, METAL)
    box(P, 'deck_base', -1.145, 1.145, y1 + 0.001, DECK_TOP - 0.025, DZ0 + 0.03, DZ1 - 0.05, WOOD_D)
    n = 8; pw = (2.25 - 7 * 0.04) / n
    for i in range(n):
        xa = -1.125 + i * (pw + 0.04)
        box(P, f'plank{i}', xa, xa + pw, DECK_TOP - 0.045, DECK_TOP, DZ0 + 0.02, DZ1 - 0.03, (WOOD, WOOD_M)[i % 2])
    box(P, 'strip_rear', -1.135, 1.135, y1 + 0.005, DECK_TOP + 0.01, DZ0 - 0.04, DZ0 + 0.025, METAL)
    # rack hinge posts and pins
    for tag, zc in (('f', RACK_F), ('r', RACK_R)):
        for s in (-1, 1):
            box(P, f'rack_post_{tag}{s}', s * 1.205, s * 1.255, y1 - 0.01, RACK_Y + 0.04, zc - 0.06, zc + 0.06, METAL_D)
        rod(P, f'rack_pin_{tag}', (-1.23, RACK_Y, zc), (1.23, RACK_Y, zc), 0.022, METAL_D, METAL_L, 6)
    wy = WHEEL['y']
    for z in (WHEEL['zf'], WHEEL['zr']):
        rod(P, f'axle{z:+.2f}', (-1.02, wy, z), (1.02, wy, z), 0.05, METAL_D, METAL_D, 6 if lod else 8)
        for s in (-1, 1):
            box(P, f'hanger{s}{z}', s * 0.64, s * 0.76, wy - 0.06, y0 + 0.01, z - 0.07, z + 0.07, METAL_D)
            pts = [V(0, 0.72, z - 0.66), V(0, 0.915, z - 0.48), V(0, 0.915, z + 0.48), V(0, 0.72, z + 0.66)]
            path_sweep(P, f'mudguard{s}{z}', pts, (1, 0, 0), [(0, s * 0.85), (0, s * 1.26), (0.050, s * 1.26), (0.050, s * 0.85)], RUBBER, RUBBER)
            box(P, f'mg_bracket{s}{z}', s * 0.79, s * 0.87, 0.80, 0.87, z + 0.52, z + 0.60, METAL_D)
            if lod: continue
            for k in range(3):                    # leaf spring under the rail
                half = 0.36 - 0.09 * k
                box(P, f'leaf{s}{z}_{k}', s * 0.655, s * 0.745, wy + 0.062 + 0.030 * k, wy + 0.088 + 0.030 * k, z - half, z + half, METAL_L if k % 2 else METAL_D)
    # drawbar, rear fork
    hy, hz = HF
    zb = DZ1
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.71, 0.88, zb + 0.05), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    zc = zb + 0.55; f = (zc - zb - 0.05) / (hz - 0.28 - zb - 0.05); xc = 0.71 + (0.07 - 0.71) * f; yc = 0.88 + (hy + 0.01 - 0.88) * f
    box(P, 'drawbar_cross', -xc, xc, yc - 0.06, yc + 0.06, zc - 0.06, zc + 0.06, METAL)
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    box(P, 'jack_mount', 0.05, JACK[0] - 0.035, JACK[1] - 0.04, JACK[1] + 0.04, JACK[2] - 0.045, JACK[2] + 0.045, METAL_D)
    hry, hrz = HR
    box(P, 'fork_front', -0.09, 0.09, hry - 0.145, y0 + 0.03, hrz + 0.125, hrz + 0.175, METAL)
    box(P, 'fork_bottom', -0.092, 0.092, hry - 0.15, hry - 0.09, hrz - 0.07, hrz + 0.132, METAL)
    box(P, 'fork_top', -0.091, 0.091, hry + 0.09, hry + 0.15, hrz - 0.07, hrz + 0.131, METAL)
    rod(P, 'fork_pin', (0, hry - 0.17, hrz), (0, hry + 0.17, hrz), 0.03, METAL_D, METAL_L, 6 if lod else 8)
    box(P, 'lamp_beam', -1.10, 1.10, 0.82, 0.88, DZ0 - 0.072, DZ0 - 0.03, METAL_D)
    tail_lamps(P, 0.96, 0.85, DZ0 - 0.125, lod)
    if lod: return P
    box(P, 'plate', -0.52, -0.16, 0.70, 0.845, DZ0 - 0.098, DZ0 - 0.07, CREAM)
    for s in (-1, 1):
        for i, z in enumerate((-4.00, -2.10, -0.30, 0.70, 2.70)):
            box(P, f'side_marker{s}_{i}', s * 1.198, s * 1.214, 0.975, 1.012, z - 0.06, z + 0.06, SIGNAL)
        for i, z in enumerate((-1.55, 0.30)):
            rod(P, f'strap_ratchet{s}_{i}', (s * 1.16, 0.922, z - 0.09), (s * 1.16, 0.922, z + 0.09), 0.040, METAL_L, METAL, 8)
        box(P, f'mudflap{s}', s * 0.87, s * 1.22, 0.30, 0.72, WHEEL['zr'] - 0.69, WHEEL['zr'] - 0.655, RUBBER)
        box(P, f'chock{s}', s * 0.81, s * 0.89, 0.60, 0.74, -0.80, -0.62, SIGNAL)
        box(P, f'chock_holder{s}', s * 0.795, s * 0.84, 0.72, 0.80, -0.77, -0.65, METAL_D)
    return P


def rack_part(tag, zc, lod):
    P = Part('Rack_' + tag)
    xs = (-1.155, -0.693, -0.231, 0.231, 0.693, 1.155) if not lod else (-1.155, -0.385, 0.385, 1.155)
    for i, x in enumerate(xs):
        top = 2.30 if abs(x) < 1 else 2.14
        box(P, f'upright{i}', x - 0.045, x + 0.045, RACK_Y - 0.03, top - 0.004, zc - 0.048, zc + 0.048, RED)
    for j, y in enumerate((1.20, 1.55, 1.90, 2.255)):
        if lod and j == 1: continue
        hx = 1.19 if y < 2.1 else 0.90
        box(P, f'bar{j}', -hx, hx, y - 0.045, y + 0.045, zc - 0.038, zc + 0.038, RED_D)
    for s in (-1, 1):
        sweep(P, f'corner{s}', V(s * 1.155, 2.10, zc), V(s * 0.86, 2.255, zc), chamf_rect(0.07, 0.07, 0.012), [(0, 1, 0), (1, 1, 0)], RED_D, RED_D, RED_D, ref=(0, 0, 1))
    return P


def stakes_part(s, tag, lod):
    """side stakes on a common shaft, swing out about Z"""
    P = Part('Stakes_' + tag)
    x = s * STAKE_X
    rod(P, 'shaft', (s * 1.222, 1.065, -3.55), (s * 1.222, 1.065, 2.20), 0.020, METAL_D, METAL_L, 6)
    for i, z in enumerate((-3.40, -2.02, -0.66, 0.70, 2.05)):
        if lod and i in (1, 3): continue
        box(P, f'stake{i}', s * 1.202, s * 1.252, 1.06, 1.72, z - 0.035, z + 0.035, METAL)
        if not lod: box(P, f'cap{i}', s * 1.198, s * 1.256, 1.70, 1.75, z - 0.042, z + 0.042, SIGNAL)
    if not lod:
        rod(P, 'rail', (s * 1.227, 1.55, -3.40), (s * 1.227, 1.55, 2.05), 0.016, METAL_L, METAL_L, 6)
    return P


def jack_part(lod):
    P = Part('Jack')
    x, y, z = JACK
    rod(P, 'pivot', (x - 0.05, y, z), (x + 0.055, y, z), 0.030, METAL_D, METAL_L, 6)
    rod(P, 'leg', (x, y + 0.05, z), (x, 0.045, z), 0.040, METAL_L, METAL_L, 6 if lod else 8)
    box(P, 'foot', x - 0.10, x + 0.10, 0.0, 0.05, z - 0.10, z + 0.10, METAL_D)
    return P


def winch_part(lod):
    P = Part('Winch')
    y, z = 0.88, DZ1 + 0.30
    rod(P, 'drum', (-0.52, y, z), (0.52, y, z), 0.048, METAL, METAL_D, 6 if lod else 10)
    for s in (-1, 1):
        rod(P, f'flange{s}', (s * 0.50, y, z), (s * 0.535, y, z), 0.085, METAL_D, METAL, 8 if lod else 12)
    if not lod:
        rod(P, 'strap', (-0.28, y, z), (0.28, y, z), 0.062, SIGNAL, SIGNAL, 10)
        wire(P, 'handle', V(0.557, y, z), V(0.557, y + 0.17, z + 0.02), 0.022, METAL_L)
        rod(P, 'handle_hub', (0.53, y, z), (0.575, y, z), 0.030, METAL_L, METAL_L, 8)
    return P, (0, y, z)


def bales_part(lod):
    """round bales as a two-layer load"""
    P = Part('Load_Bales')
    seg = 10 if lod else 16
    low = [(DECK_TOP + BALE_R + 0.004, -0.665 + 1.37 * (i - 2)) for i in range(5)]
    high = [(DECK_TOP + BALE_R + 1.125, -0.665 + 1.37 * (i - 1.5)) for i in range(4)]
    for n, (y, z) in enumerate(low + high):
        dx = (0.025, -0.02, 0.0)[n % 3]
        rod(P, f'bale{n}', (-BALE_W / 2 + dx, y, z), (BALE_W / 2 + dx, y, z), BALE_R, GRAIN, GRAIN, seg)
        if lod: continue
        for s in (-1, 1):
            ring_wheel(P, f'coil{n}_{s}', (dx + s * (BALE_W / 2 + 0.004), y, z), (1, 0, 0), 0.38, 0.020, WOOD, 10)
    return P


def wheel_part(nm, s, z, lod):
    P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], z)
    wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=0.07, lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(chassis_part(lod)), PartSpec(rack_part('Front', RACK_F, lod), (0, RACK_Y, RACK_F)),
           PartSpec(rack_part('Rear', RACK_R, lod), (0, RACK_Y, RACK_R)), PartSpec(jack_part(lod), JACK)]
    P, piv = winch_part(lod); out.append(PartSpec(P, piv))
    for tag, s in (('L', -1), ('R', 1)):
        out.append(PartSpec(stakes_part(s, tag, lod), (s * 1.222, 1.065, 0)))
    out.append(PartSpec(bales_part(lod), (0, DECK_TOP, -0.665)))
    for nm, s, z in (('Wheel_FL', -1, WHEEL['zf']), ('Wheel_FR', 1, WHEEL['zf']), ('Wheel_RL', -1, WHEEL['zr']), ('Wheel_RR', 1, WHEEL['zr'])):
        P, c = wheel_part(nm, s, z, lod); out.append(PartSpec(P, c))
    return out


m = assemble(NAME, specs(0), specs(1), [('Hitch_Front', None, V(0, *HF)), ('Hitch_Rear', None, V(0, *HR))])
report(m, budget=9000)
print('== travel')
travel_check(m, 'Rack_Front', (1, 0, 0), (-30, -60, -86), ['Chassis'], 'fold')
travel_check(m, 'Rack_Rear', (1, 0, 0), (30, 60, 86), ['Chassis'], 'fold')
travel_check(m, 'Stakes_L', (0, 0, 1), (45, 90), ['Chassis', 'Wheel_FL', 'Wheel_RL'], 'swing out')
travel_check(m, 'Stakes_R', (0, 0, 1), (-45, -90), ['Chassis', 'Wheel_FR', 'Wheel_RR'], 'swing out')
travel_check(m, 'Jack', (1, 0, 0), (45, 90), ['Chassis'], 'stow')
for ob in (m['obs']['Load_Bales'], m['low'].get('Load_Bales')):
    ob.hide_render = True
bales = m['obs'].pop('Load_Bales')
run_checks_mode = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
if run_checks_mode != 'quick':
    d = os.environ.get('PACK_CHECK') or os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID)
    os.makedirs(d, exist_ok=True)
    m['obs']['Load_Bales'] = bales; bales.hide_render = False
    render(m, os.path.join(d, ID + '_loaded.png'), REF_VIEW)
    m['obs'].pop('Load_Bales'); bales.hide_render = True
    check_renders(m, d, ID)
m['obs']['Load_Bales'] = bales; bales.hide_render = False
if run_checks_mode == 'export': export(m)
