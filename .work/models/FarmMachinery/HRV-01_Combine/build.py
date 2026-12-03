# HRV-01 Combine (FMS_Mach_Combine) - FarmMachinery pack, deep rework 2026-12-03 (REWORK_FULL.md).
# One command builds LOD0 and LOD1:
#   blender --background --factory-startup --python build.py -- build|export
#   build  = geometry + printed checks + check renders to %PACK_CHECK% (or %TEMP%/farmmachinery_check/HRV-01/)
#   export = build + FBX (with *_Low1 nodes) + collection-only .blend + preview + FBX re-import verify
# Geometry in UNITY coordinates (x right, y up, z forward). Root on the ground at the footprint centre.
# The header (ATT-03/04/05) is its own FBX on Feeder_Front: the interface frame, Feeder_Front, Hitch_Rear, Seat and
# Auger_Out keep the positions of the first version.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *

ID, NAME = 'HRV-01', PREFIX + 'Combine'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
CHECK_DIR = os.environ.get('PACK_CHECK') or os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID)

# ---------------- design numbers ----------------
WF = dict(d=1.80, w=0.90, y=0.90, x=1.35, z=1.20, lugs=16, lug_h=0.12)     # front drive wheels
WR = dict(d=1.10, w=0.50, y=0.55, x=1.00, z=-3.00, lugs=12, lug_h=0.088)   # rear steering wheels
KING_X = 0.72                                    # rear king pins
FEEDER_PIV = (0.0, 2.00, 1.60)
FEEDER_FRONT = (0.80, 4.20)                      # (y, z); interface 1.60 x 0.90, front face Z 4.20
CYL_TOP, ROD_BOT = (0.55, 0.86, 2.44), (0.55, 0.62, 3.35)                  # |x|, mirrored: feeder lift rams
AUGER_PIV = (-1.25, 3.45, -1.40)
AUGER_Y, AUGER_TIP = 3.62, 2.20
HITCH = (0.55, -4.13)
SEAT = (0.0, 2.45, 2.25)
FL = 2.18                                        # cab floor
CAB_X, CAB_Z0, CAB_Z1 = 0.87, 1.50, 3.05
DOOR_Z0, DOOR_Z1, DOOR_Y0, DOOR_Y1 = 2.05, 2.94, 2.20, 3.22
DOOR_PIV = (-0.86, (DOOR_Y0 + DOOR_Y1) / 2, DOOR_Z1)
STEER_COL = (0.0, 2.19, 2.90)
STEER_HUB = (0.0, 2.70, 2.68)
BEACON = (-0.42, 3.62, 1.78)
COVER_HINGE = (0.56, 3.43)                       # |x|, y; covers rest open (80 deg), grain visible
COVER_Z = (-1.045, 0.995)
COVER_LEN, COVER_OPEN = 0.55, 80.0
PANEL_PIV = (1.272, 2.575, -3.05)                # |x|; side service panels hinge at the top, axis Z
PULLEY = (1.14, 2.14, -2.76)                     # |x|
SCREEN = (0.45, 2.935, -2.25)
SPREAD = (0.38, 0.88, -3.80)                     # |x|; straw spreader discs


def column_axis():
    return (Vector(STEER_HUB) - Vector(STEER_COL)).normalized()


def zloft(P, n, sections, side, cap0, cap1):
    """loft of XY polygons along Z: sections = [(z, [(x, y)])]"""
    P.loft(n, [[V(x, y, z) for x, y in poly] for z, poly in sections], side, cap0, cap1)


def yring(y, hx, z0, z1):
    return [V(-hx, y, z0), V(hx, y, z0), V(hx, y, z1), V(-hx, y, z1)]


# ---------------- body ----------------
def chassis(P, lod):
    tbox(P, 'lower_body', -0.85, 0.85, 0.70, 1.95, -1.60, 2.38, 0, RED, lambda k: RED_D if k == 2 else RUBBER, RUBBER)
    tbox(P, 'upper_body', -1.30, 1.30, 1.90, 2.42, -1.62, 1.455, 0.06, RED, RED_D, RUBBER, RED)
    for s in (-1, 1):
        rod(P, f'front_axle{s}', (s * 0.70, WF['y'], WF['z']), (s * 1.16, WF['y'], WF['z']), 0.13, RUBBER, METAL_D, 8)
        rod(P, f'final_drive{s}', (s * 0.80, WF['y'], WF['z']), (s * 0.895, WF['y'], WF['z']), 0.27, METAL_D, METAL, 6 if lod else 12)
        box(P, f'cyl_bracket{s}', s * 0.50, s * 0.60, 0.795, 0.925, 2.365, 2.47, METAL_D)
        # side stripe on the grain tank
        box(P, f'stripe{s}', s * 1.395, s * 1.412, 2.56, 2.64, -1.47, 1.32, CREAM)
    # rear steering axle: pivot post, beam and king pins
    box(P, 'rear_post', -0.12, 0.12, 0.55, 1.22, WR['z'] - 0.10, WR['z'] + 0.10, RUBBER)
    box(P, 'rear_axle', -0.745, 0.745, 0.485, 0.615, WR['z'] - 0.065, WR['z'] + 0.065, RUBBER)
    for s in (-1, 1):
        rod(P, f'kingpin{s}', (s * KING_X, 0.40, WR['z']), (s * KING_X, 0.70, WR['z']), 0.055, METAL_D, METAL_L, 6 if lod else 8)
    # hitch: vertical plate under the engine rear, fork plates, vertical pin (CATALOG item 6)
    box(P, 'hitch_plate', -0.09, 0.09, 0.42, 1.22, HITCH[1] + 0.125, HITCH[1] + 0.225, METAL)
    box(P, 'fork_bottom', -0.092, 0.092, 0.44, 0.49, -4.20, -3.95, METAL)
    box(P, 'fork_top', -0.091, 0.091, 0.61, 0.66, -4.20, -3.95, METAL)
    rod(P, 'fork_pin', (0, 0.41, HITCH[1]), (0, 0.69, HITCH[1]), 0.03, METAL_D, METAL_L, 6 if lod else 8)
    # fuel tank (left) and hydraulic tank (right) between the wheels
    tbox(P, 'fuel_tank', -1.22, -0.84, 1.02, 1.74, -1.42, -0.12, 0.09, RED, RED_D, RUBBER, RED)
    tbox(P, 'hyd_tank', 0.84, 1.18, 1.16, 1.76, -1.38, -0.62, 0.07, METAL_L, METAL, RUBBER, METAL_L)
    tbox(P, 'battery', 0.84, 1.12, 1.10, 1.52, -0.52, -0.10, 0.05, RUBBER, RUBBER, RUBBER, RUBBER)
    if lod: return
    box(P, 'tie_rod', -0.70, 0.70, 0.43, 0.465, WR['z'] + 0.12, WR['z'] + 0.155, METAL_L)
    box(P, 'tie_link', -0.04, 0.04, 0.44, 0.52, WR['z'] + 0.06, WR['z'] + 0.14, METAL_D)
    for z in (-1.15, -0.40):
        box(P, f'fuel_strap{z}', -1.233, -0.83, 1.28, 1.35, z - 0.025, z + 0.025, METAL_D)
    rod(P, 'fuel_cap', (-1.04, 1.72, -0.30), (-1.04, 1.81, -0.30), 0.065, METAL_L, METAL, 10)
    rod(P, 'hyd_cap', (1.00, 1.74, -1.18), (1.00, 1.83, -1.18), 0.05, METAL_D, SIGNAL, 8)
    for i, x in enumerate((0.92, 1.04)):
        rod(P, f'terminal{i}', (x, 1.50, -0.30), (x, 1.56, -0.30), 0.028, SIGNAL if i == 0 else METAL_L, METAL, 6)
    tube_path(P, 'hose_a', [(1.00, 1.17, -0.70), (1.02, 0.96, -0.40), (0.86, 0.94, 0.30)], 0.032, RUBBER)
    tube_path(P, 'hose_b', [(0.98, 1.17, -1.20), (0.98, 0.86, -1.50), (0.80, 0.80, -1.85)], 0.032, RUBBER)


def grain_tank(P, lod):
    """open tank: outer walls, sloped shoulders, top deck and inner walls down to the floor (one closed shell)"""
    rings = [yring(2.40, 1.40, -1.55, 1.40), yring(3.15, 1.40, -1.55, 1.40), yring(3.40, 1.15, -1.30, 1.15),
             yring(3.40, 0.565, -1.06, 1.01), yring(2.72, 0.525, -1.00, 0.95)]
    side = (RED_D, RED, RED, METAL_D)
    P.loft('tank', rings, lambda j, k: side[j], RUBBER, METAL_D)
    for tag, z0, z1 in (('b', -1.10, -1.056), ('f', 1.006, 1.05)):
        box(P, f'tank_lip_{tag}', -0.60, 0.60, 3.385, 3.445, z0, z1, METAL_L)
    for s in (-1, 1):
        rod(P, f'cover_hinge{s}', (s * 0.595, 3.408, -1.03), (s * 0.595, 3.408, 0.98), 0.016, METAL_D, METAL_L, 6)
    box(P, 'auger_cradle', AUGER_PIV[0] - 0.07, AUGER_PIV[0] + 0.07, 3.18, 3.452, 1.00, 1.10, METAL)
    rod(P, 'auger_seat', (AUGER_PIV[0], 3.05, AUGER_PIV[2]), (AUGER_PIV[0], 3.30, AUGER_PIV[2]), 0.23, METAL_D, METAL, 6 if lod else 12)


def engine(P, lod):
    # core behind the service panels, deck above, skirt below, columns front and rear
    box(P, 'engine_core', -1.08, 1.08, 1.20, 2.85, -3.97, -1.52, METAL_D)
    tbox(P, 'engine_deck', -1.25, 1.25, 2.58, 2.90, -4.00, -1.50, 0.07, RED, RED_D, RUBBER, RED)
    tbox(P, 'engine_skirt', -1.248, 1.248, 1.18, 1.505, -3.998, -1.502, 0, RED, RED_D, RUBBER, RED)
    box(P, 'engine_front', -1.244, 1.244, 1.49, 2.60, -2.355, -1.504, RED_D)
    box(P, 'engine_rear', -1.243, 1.243, 1.49, 2.60, -3.996, -3.745, RED_D)
    # exhaust stack on the right and the air intake on the left
    rod(P, 'muffler', (1.00, 2.86, -3.55), (1.00, 3.28, -3.55), 0.14, METAL_D, METAL, 6 if lod else 12)
    rod(P, 'exhaust', (1.00, 3.25, -3.55), (1.00, 3.58, -3.55), 0.075, METAL, METAL_D, 6 if lod else 10)
    rod(P, 'exhaust_tip', (1.00, 3.54, -3.55), (1.00, 3.70, -3.68), 0.078, METAL, RUBBER, 6 if lod else 10)
    rod(P, 'screen_ring', (SCREEN[0], 2.88, SCREEN[2]), (SCREEN[0], 2.915, SCREEN[2]), 0.47, RUBBER, TYRE, 8 if lod else 16)
    # rear lights
    for s in (-1, 1):
        box(P, f'rear_light{s}', s * 0.84, s * 1.12, 2.36, 2.53, -4.035, -3.98, RUBBER)
        box(P, f'rear_stop{s}', s * 0.98, s * 1.095, 2.385, 2.505, -4.05, -4.03, RED)
        box(P, f'rear_turn{s}', s * 0.865, s * 0.965, 2.385, 2.505, -4.048, -4.03, SIGNAL)
    # straw hood over the spreader discs
    xprism(P, 'straw_hood', -0.68, 0.68, [(-3.70, 1.26), (-4.17, 1.06), (-4.17, 1.00), (-3.70, 1.17)], RED, RED_D)
    for s in (-1, 1):
        xprism(P, f'straw_cheek{s}', s * 0.655, s * 0.70, [(-3.68, 1.28), (-4.19, 1.07), (-4.19, 0.97), (-3.68, 1.15)], RED_D)
    if lod: return
    # engine details visible with a panel open (or through the louvres)
    for s in (-1, 1):
        rod(P, f'idler{s}', (s * 1.06, 1.74, -3.40), (s * 1.17, 1.74, -3.40), 0.155, METAL, METAL_L, 12)
        rod(P, f'idler_hub{s}', (s * 1.16, 1.74, -3.40), (s * 1.20, 1.74, -3.40), 0.05, METAL_D, SIGNAL, 8)
        for tag, a, b in (('top', (2.43, -2.81), (1.90, -3.43)), ('low', (1.86, -2.70), (1.59, -3.36))):
            rod(P, f'belt_{tag}{s}', (s * 1.135, a[0], a[1]), (s * 1.135, b[0], b[1]), 0.022, RUBBER, RUBBER, 6)
        for k, y in enumerate((1.66, 1.78, 1.90)):
            box(P, f'fins{s}_{k}', s * 1.075, s * 1.13, y, y + 0.05, -2.52, -2.40, METAL_L)
    # slow vehicle triangle and number plate
    zloft(P, 'triangle', [(-4.025, [(0.26, 2.02), (0.64, 2.02), (0.45, 2.34)]), (-3.99, [(0.26, 2.02), (0.64, 2.02), (0.45, 2.34)])], SIGNAL, SIGNAL, SIGNAL)
    zloft(P, 'triangle_core', [(-4.032, [(0.34, 2.065), (0.56, 2.065), (0.45, 2.255)]), (-4.02, [(0.34, 2.065), (0.56, 2.065), (0.45, 2.255)])], RED, RED, RED)
    box(P, 'plate', -0.22, 0.22, 1.60, 1.78, -4.012, -3.99, CREAM)
    for i in range(5):
        y = 2.08 + 0.09 * i
        box(P, f'rear_vent{i}', -0.34, 0.02, y, y + 0.045, -4.014, -3.99, TYRE)
    # rear ladder to the engine deck
    for x in (-0.98, -0.62):
        box(P, f'rladder_rail{x}', x - 0.022, x + 0.022, 1.22, 3.08, -4.095, -4.06, METAL_L)
        for y in (1.40, 2.72):
            box(P, f'rladder_foot{x}_{y}', x - 0.018, x + 0.018, y, y + 0.04, -4.07, -3.98, METAL_D)
    for i in range(6):
        y = 1.38 + 0.28 * i
        box(P, f'rladder_step{i}', -0.97, -0.63, y, y + 0.035, -4.10, -4.055, METAL)
    # deck hand rails, hatch and intake
    for s in (-1, 1):
        for k, z in enumerate((-1.72, -2.85, -3.92)):
            rod(P, f'rail_post{s}_{k}', (s * 1.14, 2.87, z), (s * 1.14, 3.22, z), 0.018, METAL_L, METAL_L, 6)
        rod(P, f'rail{s}', (s * 1.14, 3.22, -1.70), (s * 1.14, 3.22, -3.94), 0.022, METAL_L, METAL_L, 6)
    tbox(P, 'deck_hatch', -0.62, -0.05, 2.89, 2.94, -3.45, -2.80, 0.02, RED_D, RED_D, RED_D, RED_D)
    rod(P, 'intake_pipe', (-0.65, 2.87, -2.15), (-0.65, 3.12, -2.15), 0.085, RUBBER, RUBBER, 10)
    rod(P, 'intake_cap', (-0.65, 3.09, -2.15), (-0.65, 3.24, -2.15), 0.17, METAL_D, METAL, 12)


def platform(P, lod):
    for s in (-1, 1):
        box(P, f'deck{s}', s * 0.862, s * 1.42, 1.93, 2.055, 1.452, 3.04, METAL_D)
        rod(P, f'deck_brace{s}', (s * 0.80, 1.55, 2.34), (s * 1.28, 1.945, 2.66), 0.035, RUBBER, RUBBER, 6)
        if lod: continue
        for i in range(8):
            z = 1.58 + 0.185 * i
            box(P, f'deck_rib{s}_{i}', s * 0.90, s * 1.385, 2.05, 2.068, z, z + 0.045, METAL)
        # rails stay outside the swing of the door
        tube_path(P, f'deck_rail_r{s}', [(s * 1.39, 2.04, 1.50), (s * 1.39, 2.78, 1.50), (s * 1.39, 2.78, 1.90), (s * 1.39, 2.04, 1.90)], 0.022, METAL_L)
        tube_path(P, f'deck_rail_f{s}', [(s * 0.95, 2.04, 3.012), (s * 0.95, 2.62, 3.012), (s * 1.39, 2.62, 3.012), (s * 1.39, 2.04, 3.012)], 0.020, METAL_L)
    # access ladder on the left, in front of the drive wheel
    for z in (2.30, 2.74):
        rod(P, f'ladder_rail{z}', (-1.38, 1.97, z), (-1.64, 0.46, z), 0.028, METAL_D, METAL_D, 6)
        box(P, f'ladder_hang{z}', -1.43, -1.36, 1.91, 1.96, z - 0.03, z + 0.03, METAL_D)
    for i, y in enumerate((0.52, 0.86, 1.20, 1.54)):
        xc = -1.38 - 0.26 * (1.97 - y) / 1.51
        box(P, f'ladder_step{i}', xc - 0.10, xc + 0.07, y, y + 0.04, 2.305, 2.735, METAL_L)
    # extinguisher on the right deck
    rod(P, 'extinguisher', (1.22, 2.043, 1.70), (1.22, 2.44, 1.70), 0.085, RED, RED_D, 6 if lod else 10)
    if not lod:
        rod(P, 'ext_valve', (1.22, 2.42, 1.70), (1.22, 2.52, 1.70), 0.035, RUBBER, RUBBER, 8)


def cab_shell(P, lod):
    tbox(P, 'cab_base', -CAB_X, CAB_X, 1.98, FL, CAB_Z0 - 0.05, CAB_Z1 + 0.05, 0.04, CREAM, RED_D, RUBBER, CREAM_D)
    for s in (-1, 1):
        box(P, f'headlight{s}', s * 0.33, s * 0.62, 2.015, 2.125, CAB_Z1 + 0.035, CAB_Z1 + 0.085, RUBBER)
        box(P, f'headlight_lens{s}', s * 0.35, s * 0.60, 2.03, 2.11, CAB_Z1 + 0.08, CAB_Z1 + 0.098, LAMP)
        box(P, f'post_f{s}', s * 0.77, s * CAB_X, 2.17, 3.46, CAB_Z1 - 0.10, CAB_Z1, RED)
        box(P, f'post_r{s}', s * 0.77, s * CAB_X, 2.17, 3.46, CAB_Z0, CAB_Z0 + 0.10, RED)
        box(P, f'post_b{s}', s * 0.795, s * 0.868, 2.17, 3.46, DOOR_Z0 - 0.062, DOOR_Z0 - 0.002, RED)
        box(P, f'sill_r{s}', s * 0.775, s * 0.862, 2.175, 2.245, CAB_Z0 + 0.09, DOOR_Z0 - 0.05, RED)
        box(P, f'transom{s}', s * 0.790, s * 0.864, DOOR_Y1 + 0.004, 3.38, DOOR_Z0 - 0.01, CAB_Z1 - 0.09, RED)
    box(P, 'sill_front', -0.78, 0.78, 2.175, 2.245, CAB_Z1 - 0.075, CAB_Z1 - 0.008, RED)
    box(P, 'sill_back', -0.78, 0.78, 2.175, 2.245, CAB_Z0 + 0.008, CAB_Z0 + 0.075, RED)
    # right side is fixed: sill and middle bar under the long pane
    box(P, 'sill_right', 0.795, 0.862, 2.178, 2.255, DOOR_Z0 - 0.01, CAB_Z1 - 0.09, RED)
    tbox(P, 'rail_top', -0.855, 0.855, 3.355, 3.47, CAB_Z0 + 0.015, CAB_Z1 - 0.015, 0, RED, RED_D, CREAM_D)
    tbox(P, 'roof_stripe', -0.97, 0.97, 3.445, 3.505, CAB_Z0 - 0.09, CAB_Z1 + 0.13, 0, CREAM, CREAM, CREAM_D)
    tbox(P, 'roof', -0.95, 0.95, 3.49, 3.62, CAB_Z0 - 0.08, CAB_Z1 + 0.11, 0.065, RED, RED_D, RED_D, RED)
    for s in (-1, 1):
        rod(P, f'mirror_arm{s}', (s * 0.84, 3.30, CAB_Z1 - 0.035), (s * 1.13, 3.33, CAB_Z1 + 0.09), 0.022, RUBBER, RUBBER, 6)
        tbox(P, f'mirror{s}', *span(s * 1.095, s * 1.17), 2.86, 3.37, CAB_Z1 + 0.04, CAB_Z1 + 0.15, 0, RUBBER,
             lambda k: METAL_L if k == 0 else RUBBER, RUBBER)
    rod(P, 'beacon_base', (BEACON[0], 3.58, BEACON[2]), (BEACON[0], BEACON[1] + 0.015, BEACON[2]), 0.092, RUBBER, METAL_D, 8)
    if lod: return
    tbox(P, 'roof_hatch', -0.28, 0.30, 3.61, 3.65, 2.05, 2.60, 0.015, CREAM, CREAM_D, CREAM_D)
    for s in (-1, 1):
        for tag, z0, z1, face in (('f', CAB_Z1 + 0.10, CAB_Z1 + 0.175, 2), ('r', CAB_Z0 - 0.13, CAB_Z0 - 0.07, 0)):
            for k, (xa, xb) in enumerate(((0.30, 0.46), (0.62, 0.78))):
                if tag == 'r' and k == 0: continue
                tbox(P, f'worklight_{tag}{s}_{k}', *span(s * xa, s * xb), 3.50, 3.60, z0, z1, 0, RUBBER,
                     lambda i, face=face: LAMP if i == face else RUBBER, RUBBER)
    rod(P, 'antenna', (0.70, 3.60, 1.62), (0.74, 3.99, 1.55), 0.008, RUBBER, RUBBER, 6)
    rod(P, 'wiper_arm', (0.12, 3.35, CAB_Z1 - 0.012), (-0.18, 2.78, CAB_Z1 - 0.008), 0.011, RUBBER, RUBBER, 6)
    rod(P, 'wiper_blade', (-0.30, 2.90, CAB_Z1 - 0.006), (-0.05, 2.62, CAB_Z1 - 0.006), 0.014, RUBBER, RUBBER, 6)
    for k, y in enumerate((2.52, 3.02)):
        box(P, f'door_hinge{k}', -0.895, -0.855, y - 0.05, y + 0.05, DOOR_Z1 + 0.008, CAB_Z1 - 0.025, METAL_D)
    tube_path(P, 'grab_door', [(-0.862, 2.45, DOOR_Z0 - 0.032), (-0.925, 2.50, DOOR_Z0 - 0.032), (-0.925, 3.05, DOOR_Z0 - 0.032), (-0.862, 3.10, DOOR_Z0 - 0.032)], 0.017, METAL_L)


def interior(P, lod):
    box(P, 'floor_mat', -0.74, 0.74, FL - 0.012, FL + 0.018, CAB_Z0 + 0.09, CAB_Z1 - 0.09, RUBBER)
    box(P, 'seat_post', -0.12, 0.12, FL + 0.004, 2.36, 2.10, 2.30, METAL_D)
    tbox(P, 'cushion', -0.25, 0.25, 2.345, 2.47, 1.99, 2.45, 0.035, WOOD, WOOD_D, WOOD_D, WOOD)
    sweep(P, 'backrest', V(0, 2.43, 2.02), V(0, 3.00, 1.89), chamf_rect(0.46, 0.12, 0.03), [(0, 1, 0), (1, 0.92, 0)],
          WOOD, WOOD_D, WOOD, ref=(1, 0, 0))
    tbox(P, 'console', 0.33, 0.66, FL + 0.005, 2.55, 1.93, 2.48, 0.03, METAL_D, RUBBER, RUBBER, METAL_D)
    tbox(P, 'dash', -0.22, 0.22, FL + 0.003, 2.43, 2.88, 2.968, 0.03, RUBBER, RUBBER, RUBBER, RUBBER)
    if lod: return
    sweep(P, 'headrest', V(0, 2.98, 1.894), V(0, 3.14, 1.857), chamf_rect(0.26, 0.11, 0.03), [(0, 1, 0), (1, 0.85, 0)],
          WOOD_D, WOOD_D, WOOD_D, ref=(1, 0, 0))
    for s in (-1, 1):
        box(P, f'armrest_post{s}', s * 0.24, s * 0.278, 2.44, 2.62, 2.04, 2.08, METAL_D)
        box(P, f'armrest{s}', s * 0.23, s * 0.305, 2.61, 2.66, 2.02, 2.34, RUBBER)
    rod(P, 'column', STEER_COL, tuple(Vector(STEER_HUB) - column_axis() * 0.035), 0.030, METAL_D, METAL_D, 8)
    rod(P, 'column_boot', tuple(Vector(STEER_COL) - column_axis() * 0.006), tuple(Vector(STEER_COL) + column_axis() * 0.14), 0.055, RUBBER, RUBBER, 8)
    # drive joystick, throttle and two switches on the console
    for i, (x, z, top, r, knob) in enumerate(((0.43, 2.38, 2.76, 0.036, RED), (0.56, 2.22, 2.70, 0.026, SIGNAL), (0.57, 2.04, 2.66, 0.024, LAMP))):
        rod(P, f'lever{i}', (x, 2.53, z), (x, top, z + 0.03), 0.014, METAL_L, METAL_L, 6)
        rod(P, f'knob{i}', (x, top - 0.02, z + 0.028), (x, top + 0.05, z + 0.034), r, knob, knob, 8)
    for i in range(4):
        box(P, f'switch{i}', 0.39 + 0.065 * i, 0.425 + 0.065 * i, 2.545, 2.568, 2.10, 2.135, (CREAM, SIGNAL, CREAM, RED)[i])
    # yield monitor on an arm from the right front post
    rod(P, 'monitor_arm', (0.78, 2.72, 2.96), (0.56, 2.82, 2.86), 0.018, METAL_D, METAL_D, 6)
    box(P, 'monitor', 0.40, 0.66, 2.76, 2.96, 2.82, 2.88, RUBBER)
    box(P, 'screen', 0.425, 0.635, 2.782, 2.938, 2.808, 2.822, GLASS)
    for i, x in enumerate((-0.34, -0.20, 0.17)):
        sweep(P, f'pedal{i}', V(x, FL + 0.012, 2.87), V(x, 2.31, 2.80), chamf_rect(0.09, 0.028, 0.006),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_L, ref=(1, 0, 0))
    tbox(P, 'cooler', -0.70, -0.40, FL + 0.01, 2.42, 1.62, 1.90, 0.02, CREAM, CREAM_D, CREAM_D, CREAM)


def body_part(lod):
    P = Part('Body')
    chassis(P, lod); grain_tank(P, lod); engine(P, lod); platform(P, lod); cab_shell(P, lod); interior(P, lod)
    return P


def pane(P, n, x0, x1, y0, y1, z0, z1):
    box(P, n, x0, x1, y0, y1, z0, z1, GLASS)


def body_glass():
    P = Part('Body_Glass')
    pane(P, 'windshield', -0.778, 0.778, 2.235, 3.362, CAB_Z1 - 0.036, CAB_Z1 - 0.024)
    pane(P, 'rear_window', -0.778, 0.778, 2.235, 3.362, CAB_Z0 + 0.024, CAB_Z0 + 0.036)
    for s in (-1, 1):
        pane(P, f'quarter{s}', s * 0.822, s * 0.834, 2.236, 3.361, CAB_Z0 + 0.092, DOOR_Z0 - 0.052)
    pane(P, 'right_window', 0.822, 0.834, 2.245, 3.225, DOOR_Z0 - 0.006, CAB_Z1 - 0.095)
    return P


# ---------------- door ----------------
def rect_zy(z0, z1, y0, y1):
    return [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]


def door_part(lod):
    P = Part('Door_L')
    xframe(P, 'frame', -0.866, -0.800, rect_zy(DOOR_Z0, DOOR_Z1, DOOR_Y0, DOOR_Y1),
           rect_zy(DOOR_Z0 + 0.062, DOOR_Z1 - 0.062, DOOR_Y0 + 0.062, DOOR_Y1 - 0.062), RED)
    if lod: return P
    box(P, 'handle', -0.898, -0.860, 2.66, 2.70, DOOR_Z0 + 0.012, DOOR_Z0 + 0.17, RUBBER)
    return P


def door_glass():
    P = Part('Door_L_Glass')
    pane(P, 'door_pane', -0.839, -0.827, DOOR_Y0 + 0.05, DOOR_Y1 - 0.05, DOOR_Z0 + 0.05, DOOR_Z1 - 0.05)
    return P


def steering_wheel(lod):
    P = Part('SteeringWheel')
    a = column_axis(); c = Vector(STEER_HUB)
    ring_wheel(P, 'rim', c, a, 0.175, 0.018, RUBBER, 14 if not lod else 8)
    e1 = Vector((1, 0, 0)); e2 = a.cross(e1)
    rod(P, 'spoke_bar', c - e1 * 0.170, c + e1 * 0.170, 0.012, METAL_D, METAL_D, 6)
    rod(P, 'spoke_low', c, c - e2 * 0.170, 0.0105, METAL_D, METAL_D, 6)
    rod(P, 'boss', c - a * 0.045, c + a * 0.022, 0.040, METAL_D, RED, 8)
    return P


def beacon_part(lod):
    P = Part('Beacon')
    x, y, z = BEACON
    rod(P, 'dome', (x, y, z), (x, y + 0.14, z), 0.072, SIGNAL, SIGNAL, 8 if lod else 10)
    box(P, 'reflector', x - 0.077, x + 0.014, y + 0.025, y + 0.105, z - 0.013, z + 0.013, LAMP)
    rod(P, 'cap', (x, y + 0.13, z), (x, y + 0.165, z), 0.052, RUBBER, RUBBER, 8)
    return P


# ---------------- feeder and its lift rams ----------------
def ring_c(z, yc, w, h, c):
    return [V(x, yc + y, z) for x, y in chamf_rect(w, h, c)]


def feeder_part(lod):
    """inclined feeder housing; the interface frame 1.60 x 0.90 (front face Z 4.20) is the header contract"""
    P = Part('Feeder')
    fy, fz = FEEDER_FRONT
    rings = [ring_c(1.70, 1.78, 1.60, 0.60, 0.06), ring_c(fz - 0.10, fy, 1.60, 0.90, 0.06), ring_c(fz, fy, 1.60, 0.90, 0.06),
             ring_c(fz, fy, 1.40, 0.70, 0.02), ring_c(fz - 0.25, fy, 1.40, 0.70, 0.02)]
    outer = {3: RED, 2: RED, 4: RED, 1: RED_D, 5: RED_D, 0: RED_D, 6: RED_D, 7: RUBBER}
    P.loft('feeder', rings, lambda j, k: outer[k] if j < 2 else (RED_D if j == 2 else METAL_D), RED_D, TYRE)
    for s in (-1, 1):
        box(P, f'eye{s}', s * 0.50, s * 0.60, 0.575, 0.74, 3.29, 3.41, METAL_D)
    if lod: return P
    # top inspection lid, chain drive guard on the left and conveyor slats in the mouth
    sweep(P, 'lid', V(0, 1.817, 2.50), V(0, 1.454, 3.55), chamf_rect(0.86, 0.045, 0.008), [(0, 1, 0), (1, 1, 0)], RED_D, RED_D, RED_D, ref=(1, 0, 0))
    sweep(P, 'chain_guard', V(-0.815, 1.47, 2.50), V(-0.815, 0.95, 3.75), chamf_rect(0.05, 0.22, 0.012), [(0, 1, 0), (1, 0.72, 0)], METAL_D, METAL, METAL, ref=(1, 0, 0))
    for i in range(4):
        y = 0.52 + 0.17 * i
        box(P, f'slat{i}', -0.66, 0.66, y, y + 0.045, 3.944, 3.985, METAL)
    return P


def piston(side, tag, kind, lod):
    """feeder lift ram: the barrel hangs on the body, the rod on the feeder; the script aims them"""
    s = side
    top = V(s * CYL_TOP[0], CYL_TOP[1], CYL_TOP[2]); bot = V(s * ROD_BOT[0], ROD_BOT[1], ROD_BOT[2])
    if kind == 'Cyl':
        P = Part(f'Piston_{tag}_Cyl')
        rod(P, 'barrel', top, top.lerp(bot, 0.62), 0.058, RED, METAL_D, 6 if lod else 10)
        if not lod: rod(P, 'eye_top', top - V(0.065, 0, 0), top + V(0.065, 0, 0), 0.040, METAL_D, METAL_D, 8)
        return P, tuple(top)
    P = Part(f'Piston_{tag}_Rod')
    rod(P, 'ram', bot, bot.lerp(top, 0.64), 0.033, METAL_L, METAL_L, 6 if lod else 8)
    if not lod: rod(P, 'eye_bottom', bot - V(0.062, 0, 0), bot + V(0.062, 0, 0), 0.040, METAL_D, METAL_D, 8)
    return P, tuple(bot)


# ---------------- unloading auger ----------------
def auger_part(lod):
    P = Part('Auger_Unload')
    x, _, z0 = AUGER_PIV
    n = 8 if lod else 12
    rod(P, 'riser', (x, 3.22, z0), (x, AUGER_Y + 0.02, z0), 0.17, METAL, METAL_D, n)
    rod(P, 'elbow', (x, AUGER_Y, z0 - 0.19), (x, AUGER_Y, z0 + 0.22), 0.215, METAL_D, METAL_D, n)
    rod(P, 'tube', (x, AUGER_Y, z0 + 0.18), (x, AUGER_Y, AUGER_TIP - 0.10), 0.172, METAL_L, METAL_D, n)
    rod(P, 'stripe', (x, AUGER_Y, AUGER_TIP - 0.55), (x, AUGER_Y, AUGER_TIP - 0.40), 0.182, SIGNAL, SIGNAL, n)
    rod(P, 'head', (x, AUGER_Y, AUGER_TIP - 0.16), (x, AUGER_Y, AUGER_TIP + 0.13), 0.197, METAL_D, METAL, n)
    rod(P, 'boot', (x, AUGER_Y - 0.10, AUGER_TIP), (x, 3.265, AUGER_TIP), 0.125, RUBBER, TYRE, n)
    if lod: return P
    for k, z in enumerate((z0 + 0.95, z0 + 2.15)):
        rod(P, f'flange{k}', (x, AUGER_Y, z - 0.03), (x, AUGER_Y, z + 0.03), 0.198, METAL_D, METAL_D, 12)
    box(P, 'tip_lamp', x - 0.075, x + 0.075, AUGER_Y + 0.175, AUGER_Y + 0.265, AUGER_TIP - 0.06, AUGER_TIP + 0.05, RUBBER)
    box(P, 'tip_lens', x - 0.055, x + 0.055, AUGER_Y + 0.19, AUGER_Y + 0.25, AUGER_TIP + 0.045, AUGER_TIP + 0.062, LAMP)
    rod(P, 'truss', (x, AUGER_Y + 0.31, z0 + 0.05), (x, AUGER_Y + 0.16, z0 + 2.15), 0.016, METAL, METAL, 6)
    rod(P, 'truss_post', (x, AUGER_Y + 0.17, z0 + 0.05), (x, AUGER_Y + 0.325, z0 + 0.05), 0.026, METAL_D, METAL_D, 6)
    return P


# ---------------- grain tank covers and load ----------------
def cover_part(s, tag, lod):
    P = Part('Tank_Cover_' + tag)
    a = math.radians(COVER_OPEN); hx, hy = s * COVER_HINGE[0], COVER_HINGE[1]
    d = (s * math.cos(a), math.sin(a)); n = (s * math.sin(a), -math.cos(a))
    def pt(u, w): return (hx + d[0] * u + n[0] * w, hy + d[1] * u + n[1] * w)
    plate = [pt(0.0, 0.0), pt(COVER_LEN - 0.003, 0.0), pt(COVER_LEN - 0.003, 0.032), pt(0.0, 0.032)]
    zloft(P, 'plate', [(COVER_Z[0], plate), (COVER_Z[1], plate)], lambda j, k: RED_D if k == 3 else RED, RED, RED)
    if lod: return P
    for i, z in enumerate((-0.72, -0.06, 0.60)):
        rib = [pt(0.03, 0.028), pt(COVER_LEN - 0.04, 0.028), pt(COVER_LEN - 0.04, 0.052), pt(0.03, 0.052)]
        zloft(P, f'rib{i}', [(z, rib), (z + 0.09, rib)], RED_D, RED_D, RED_D)
    edge = [pt(COVER_LEN - 0.05, -0.008), pt(COVER_LEN, -0.008), pt(COVER_LEN, 0.040), pt(COVER_LEN - 0.05, 0.040)]
    zloft(P, 'edge', [(COVER_Z[0] - 0.006, edge), (COVER_Z[1] + 0.006, edge)], CREAM, CREAM, CREAM)
    return P


def grain_part(lod):
    P = Part('Load_Grain')
    P.loft('heap', [yring(2.726, 0.505, -0.985, 0.935), yring(3.17, 0.515, -0.99, 0.94),
                    yring(3.335, 0.34, -0.74, 0.66), yring(3.415, 0.07, -0.30, 0.18)], GRAIN, GRAIN, GRAIN)
    return P


# ---------------- service panels, drives, straw spreader ----------------
def panel_part(s, tag, lod):
    P = Part('Panel_' + tag)
    z0, z1, y0, y1 = -3.742, -2.358, 1.508, 2.575
    xframe(P, 'frame', s * 1.252, s * 1.296, rect_zy(z0, z1, y0, y1), rect_zy(z0 + 0.10, z1 - 0.10, y0 + 0.10, y1 - 0.10), RED)
    count = 3 if lod else 6
    for i in range(count):
        y = y0 + 0.135 + (y1 - y0 - 0.27) * i / max(1, count - 1) - 0.028
        box(P, f'louvre{i}', s * 1.256, s * 1.284, y, y + (0.10 if lod else 0.056), z0 + 0.085, z1 - 0.085, METAL_D)
    if lod: return P
    box(P, 'latch', s * 1.288, s * 1.325, y0 + 0.025, y0 + 0.075, -3.14, -2.96, RUBBER)
    return P


def pulley_part(s, tag, lod):
    P = Part('Pulley_' + tag)
    x, y, z = s * PULLEY[0], PULLEY[1], PULLEY[2]
    ring_wheel(P, 'rim', (x, y, z), (1, 0, 0), 0.275, 0.030, METAL_D, 8 if lod else 18)
    rod(P, 'hub', (s * 1.065, y, z), (s * 1.19, y, z), 0.075, METAL, SIGNAL, 6 if lod else 10)
    for k in range(2 if lod else 3):
        t = math.pi * k / (2 if lod else 3) + 0.3
        u = V(0, math.cos(t), math.sin(t)) * 0.262
        rod(P, f'spoke{k}', V(x + s * 0.002 * k, y, z) - u, V(x + s * 0.002 * k, y, z) + u, 0.024, CREAM, CREAM, 6)
    return P, (x, y, z)


def screen_part(lod):
    P = Part('Screen_Rotor')
    x, y, z = SCREEN
    ring_wheel(P, 'rim', (x, y, z), (0, 1, 0), 0.405, 0.024, METAL_L, 8 if lod else 16)
    rod(P, 'hub', (x, y - 0.03, z), (x, y + 0.045, z), 0.085, METAL_L, METAL, 6 if lod else 10)
    for k in range(2 if lod else 4):
        t = math.pi * k / (2 if lod else 4)
        u = V(math.cos(t), 0, math.sin(t)) * 0.40
        rod(P, f'arm{k}', V(x, y + 0.003 * k, z) - u, V(x, y + 0.003 * k, z) + u, 0.020, METAL, METAL, 6)
    if not lod:
        ring_wheel(P, 'mid', (x, y + 0.004, z), (0, 1, 0), 0.24, 0.012, METAL, 14)
    return P


def spreader_part(s, tag, lod):
    P = Part('Spreader_' + tag)
    x, y, z = s * SPREAD[0], SPREAD[1], SPREAD[2]
    rod(P, 'disc', (x, y - 0.015, z), (x, y + 0.015, z), 0.235, METAL, METAL_D, 8 if lod else 14)
    rod(P, 'shaft', (x, y, z), (x, 1.27, z), 0.032, METAL_D, METAL_D, 6)
    for k in range(4):
        t = math.pi / 2 * k + 0.4
        a = V(math.cos(t), 0, math.sin(t))
        sweep(P, f'paddle{k}', V(x, y - 0.045, z) + a * 0.05, V(x, y - 0.045, z) + a * 0.245,
              chamf_rect(0.028, 0.062, 0.006), [(0, 1, 0), (1, 1, 0)], SIGNAL, SIGNAL, SIGNAL, ref=(-math.sin(t), 0, math.cos(t)))
    return P, (x, y, z)


# ---------------- rear steering and wheels ----------------
def steer_part(s, tag, lod):
    P = Part('Steer_' + tag)
    y, z = WR['y'], WR['z']
    box(P, 'knuckle', s * (KING_X - 0.05), s * (KING_X + 0.075), y - 0.092, y + 0.092, z - 0.082, z + 0.082, METAL_D)
    rod(P, 'spindle', (s * KING_X, y, z), (s * 0.97, y, z), 0.062, METAL, METAL, 6 if lod else 8)
    if not lod:
        rod(P, 'arm', (s * (KING_X + 0.02), 0.45, z + 0.04), (s * (KING_X - 0.02), 0.448, z + 0.15), 0.026, METAL_D, METAL_D, 6)
    return P


def wheel_part(nm, W, s, lod):
    P = Part(nm); c = (s * W['x'], W['y'], W['z'])
    wheel(P, c, W['d'], W['w'], W['lugs'], outer=s, lug_h=W['lug_h'], lod=lod)
    return P, c


# ---------------- model ----------------
def specs(lod):
    out = [PartSpec(body_part(lod))]
    out.append(PartSpec(feeder_part(lod), FEEDER_PIV))
    out.append(PartSpec(auger_part(lod), AUGER_PIV))
    out.append(PartSpec(door_part(lod), DOOR_PIV))
    if not lod:
        out.append(PartSpec(body_glass(), (0, 0, 0), glass=True))
        out.append(PartSpec(door_glass(), DOOR_PIV, glass=True))
    out.append(PartSpec(steering_wheel(lod), STEER_HUB))
    out.append(PartSpec(beacon_part(lod), BEACON))
    out.append(PartSpec(grain_part(lod), (0, 2.72, 0)))
    out.append(PartSpec(screen_part(lod), SCREEN))
    for tag, s in (('L', -1), ('R', 1)):
        out.append(PartSpec(cover_part(s, tag, lod), (s * COVER_HINGE[0], COVER_HINGE[1], 0)))
        out.append(PartSpec(panel_part(s, tag, lod), (s * PANEL_PIV[0], PANEL_PIV[1], PANEL_PIV[2])))
        P, piv = pulley_part(s, tag, lod); out.append(PartSpec(P, piv))
        P, piv = spreader_part(s, tag, lod); out.append(PartSpec(P, piv))
        P, piv = piston(s, tag, 'Cyl', lod); out.append(PartSpec(P, piv))
        P, piv = piston(s, tag, 'Rod', lod); out.append(PartSpec(P, piv, parent=None if lod else 'Feeder'))
    for tag, s in (('FL', -1), ('FR', 1)):
        P, c = wheel_part('Wheel_' + tag, WF, s, lod); out.append(PartSpec(P, c))
    for tag, s in (('RL', -1), ('RR', 1)):
        out.append(PartSpec(steer_part(s, tag, lod), (s * KING_X, WR['y'], WR['z'])))
        P, c = wheel_part('Wheel_' + tag, WR, s, lod); out.append(PartSpec(P, c, parent=None if lod else 'Steer_' + tag))
    return out


EMPTIES = [('Feeder_Front', 'Feeder', V(0, *FEEDER_FRONT)), ('Auger_Out', 'Auger_Unload', V(AUGER_PIV[0], 3.25, AUGER_TIP)),
           ('Hitch_Rear', None, V(0, *HITCH)), ('Seat', None, V(*SEAT))]

m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=12000)
print('== travel')
for tag in ('RL', 'RR'):
    travel_check(m, 'Steer_' + tag, (0, 1, 0), (-28, -14, 14, 28), ['Body', 'Spreader_L', 'Spreader_R', 'Panel_L', 'Panel_R'], 'steering')
travel_check(m, 'Door_L', (0, 1, 0), (10, 25, 45, 70, 85), ['Body', 'Body_Glass', 'Auger_Unload'], 'open')
travel_check(m, 'Feeder', (1, 0, 0), (-6, -3, 3, 6), ['Body', 'Wheel_FL', 'Wheel_FR'], 'lift / lower')
travel_check(m, 'Auger_Unload', (0, 1, 0), (-20, -45, -70, -95), ['Body', 'Body_Glass', 'Tank_Cover_L', 'Door_L'], 'unfold')
travel_check(m, 'Tank_Cover_L', (0, 0, 1), (-25, -50, -75, -100), ['Body', 'Load_Grain', 'Auger_Unload'], 'close')
travel_check(m, 'Tank_Cover_R', (0, 0, 1), (25, 50, 75, 100), ['Body', 'Load_Grain'], 'close')
travel_check(m, 'Panel_L', (0, 0, 1), (-20, -40, -65), ['Body', 'Pulley_L', 'Wheel_RL'], 'open')
travel_check(m, 'Panel_R', (0, 0, 1), (20, 40, 65), ['Body', 'Pulley_R', 'Wheel_RR'], 'open')
os.makedirs(CHECK_DIR, exist_ok=True)
check_renders(m, CHECK_DIR, ID)
if MODE == 'export':
    export(m)
