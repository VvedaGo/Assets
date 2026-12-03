# HRV-03 ForageHarvester (FMS_Mach_ForageHarvester) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# One run builds LOD0 and LOD1. Geometry in UNITY coordinates; root on the ground at the footprint centre.
# The header (ATT-05 / ATT-04) is its own FBX on Feeder_Front. Unchanged from the first version: Feeder_Front, the
# 1.60 x 0.90 interface frame, Spout / Spout_Tip hinges, Spout_Out, Seat, wheel positions, bbox 3.50 x 4.88 x 6.52.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'HRV-03', PREFIX + 'ForageHarvester'
WF = dict(d=1.80, w=0.75, x=1.375, y=0.90, z=1.64, lugs=16, lug_h=0.12)
WR = dict(d=1.20, w=0.55, x=1.20, y=0.60, z=-1.86, lugs=12, lug_h=0.096)
KING_X = 0.915
FEEDER_PIV = (0.0, 1.40, 1.99)
FEEDER_FRONT = (0.80, 2.94)                      # (y, z)
SPOUT_PIV = (0.0, 2.90, 0.14)
TIP_PIV = (0.0, 4.30, -2.26)
SPOUT_OUT = (0.0, 3.85, -2.76)
SEAT = (0.0, 2.65, 2.19)
HITCH_NONE = None
FL = 2.40                                        # cab floor
CAB_X, CAB_Z0, CAB_Z1 = 0.85, 1.34, 3.14
DOOR_Z0, DOOR_Z1, DOOR_Y0, DOOR_Y1 = 1.55, 2.385, 2.42, 3.34
DOOR_PIV = (-0.86, (DOOR_Y0 + DOOR_Y1) / 2, DOOR_Z1)
STEER_COL = (0.0, 2.41, 2.93)
STEER_HUB = (0.0, 2.90, 2.71)
BEACON = (0.0, 3.60, 1.62)
PANEL_PIV = (1.272, 2.575, -1.85)
PULLEY = (1.14, 2.16, -1.55)
SCREEN = (0.50, 2.935, -2.38)
ROLL_Z = 2.80
ROLLS = (('Roll_Upper', 0.935), ('Roll_Lower', 0.665))
CYL_A, ROD_B = (0.55, 0.66, 1.98), (0.55, 0.455, 2.62)                     # |x|: feeder lift rams
TIP_A, TIP_B = (0.0, 4.822, -1.62), (0.0, 4.58, -2.44)              # spout hood ram
SPOUT_PTS = [(2.95, 0.14), (3.95, 0.12), (4.50, -0.24), (4.62, -1.01), (4.52, -1.76), (4.30, -2.26)]  # (y, z)


def column_axis():
    return (Vector(STEER_HUB) - Vector(STEER_COL)).normalized()


def octo(r):
    return [(r * math.cos(math.pi / 8 + k * math.pi / 4), r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


# ---------------- body ----------------
def chassis(P, lod):
    box(P, 'front_lower', -0.85, 0.85, 0.78, 1.87, -0.46, 2.54, RUBBER)
    box(P, 'rear_lower', -0.56, 0.56, 0.75, 1.285, -3.12, -0.45, RUBBER)
    rod(P, 'drive_axle', (-1.14, WF['y'], WF['z']), (1.14, WF['y'], WF['z']), 0.115, RUBBER, METAL_D, 8)
    box(P, 'rear_post', -0.12, 0.12, 0.53, 0.76, WR['z'] - 0.10, WR['z'] + 0.10, RUBBER)
    box(P, 'rear_axle', -0.94, 0.94, 0.535, 0.665, WR['z'] - 0.065, WR['z'] + 0.065, RUBBER)
    for s in (-1, 1):
        rod(P, f'final_drive{s}', (s * 0.83, WF['y'], WF['z']), (s * 1.02, WF['y'], WF['z']), 0.27, METAL_D, METAL, 6 if lod else 12)
        rod(P, f'kingpin{s}', (s * KING_X, 0.45, WR['z']), (s * KING_X, 0.75, WR['z']), 0.055, METAL_D, METAL_L, 6 if lod else 8)
        box(P, f'ram_bracket{s}', s * 0.50, s * 0.60, 0.61, 0.80, CYL_A[2] - 0.06, CYL_A[2] + 0.06, METAL_D)
    tbox(P, 'fuel_tank', -1.22, -0.84, 1.02, 1.74, -0.58, 0.52, 0.09, RED, RED_D, RUBBER, RED)
    tbox(P, 'hyd_tank', 0.84, 1.20, 1.14, 1.74, -0.30, 0.47, 0.07, METAL_L, METAL, RUBBER, METAL_L)
    tbox(P, 'battery', 0.84, 1.14, 1.06, 1.46, -0.62, -0.34, 0.05, RUBBER, RUBBER, RUBBER, RUBBER)
    if lod: return
    box(P, 'tie_rod', -0.90, 0.90, 0.47, 0.505, WR['z'] + 0.13, WR['z'] + 0.165, METAL_L)
    box(P, 'tie_link', -0.04, 0.04, 0.48, 0.57, WR['z'] + 0.06, WR['z'] + 0.15, METAL_D)
    for z in (-0.36, 0.30):
        box(P, f'fuel_strap{z}', -1.233, -0.83, 1.274, 1.35, z - 0.025, z + 0.025, METAL_D)
    rod(P, 'fuel_cap', (-1.04, 1.72, 0.30), (-1.04, 1.81, 0.30), 0.065, METAL_L, METAL, 10)
    rod(P, 'hyd_cap', (1.02, 1.72, 0.28), (1.02, 1.81, 0.28), 0.05, METAL_D, SIGNAL, 8)
    for s in (-1, 1):
        tube_path(P, f'hose{s}', [(s * 0.70, 1.00, -0.45), (s * 0.66, 0.92, -1.15), (s * 0.58, 0.96, -2.60)], 0.032, RUBBER)


def engine(P, lod):
    box(P, 'engine_core', -1.08, 1.08, 1.283, 2.85, -3.14, 0.488, METAL_D)
    tbox(P, 'engine_deck', -1.25, 1.25, 2.58, 2.90, -3.17, 0.54, 0.12, RED, RED_D, RUBBER, RED)
    tbox(P, 'engine_skirt', -1.248, 1.248, 1.268, 1.756, -3.168, 0.538, 0, RED, RED_D, RUBBER, RED)
    box(P, 'engine_front', -1.244, 1.244, 1.745, 2.60, -1.035, 0.536, RED_D)
    box(P, 'engine_rear', -1.243, 1.243, 1.745, 2.60, -3.166, -2.665, RED_D)
    rod(P, 'turret', (0, 2.87, SPOUT_PIV[2]), (0, 3.00, SPOUT_PIV[2]), 0.47, METAL_D, METAL, 8 if lod else 16)
    rod(P, 'muffler', (-0.82, 2.86, -1.30), (-0.82, 3.24, -1.30), 0.15, METAL_D, METAL, 6 if lod else 12)
    rod(P, 'exhaust', (-0.82, 3.21, -1.30), (-0.82, 3.56, -1.30), 0.08, METAL, METAL_D, 6 if lod else 10)
    rod(P, 'exhaust_tip', (-0.82, 3.52, -1.30), (-0.82, 3.68, -1.43), 0.083, METAL, RUBBER, 6 if lod else 10)
    rod(P, 'screen_ring', (SCREEN[0], 2.88, SCREEN[2]), (SCREEN[0], 2.915, SCREEN[2]), 0.47, RUBBER, TYRE, 8 if lod else 16)
    for s in (-1, 1):
        box(P, f'rear_light{s}', s * 0.80, s * 1.09, 2.34, 2.51, -3.20, -3.15, RUBBER)
        box(P, f'rear_stop{s}', s * 0.955, s * 1.065, 2.365, 2.485, -3.215, -3.195, RED)
        box(P, f'rear_turn{s}', s * 0.825, s * 0.935, 2.365, 2.485, -3.213, -3.195, SIGNAL)
        # side stripe over the front half of the engine bay
        box(P, f'stripe{s}', s * 1.24, s * 1.262, 2.40, 2.48, -0.96, 0.49, CREAM)
    if lod: return
    for s in (-1, 1):
        rod(P, f'idler{s}', (s * 1.06, 1.93, -2.30), (s * 1.17, 1.93, -2.30), 0.15, METAL, METAL_L, 12)
        rod(P, f'idler_hub{s}', (s * 1.16, 1.93, -2.30), (s * 1.20, 1.93, -2.30), 0.05, METAL_D, SIGNAL, 8)
        for tag, a, b in (('top', (2.44, -1.60), (2.08, -2.33)), ('low', (1.88, -1.50), (1.79, -2.26))):
            rod(P, f'belt_{tag}{s}', (s * 1.135, a[0], a[1]), (s * 1.135, b[0], b[1]), 0.022, RUBBER, RUBBER, 6)
        for k, y in enumerate((1.86, 1.98, 2.10)):
            box(P, f'fins{s}_{k}', s * 1.075, s * 1.13, y, y + 0.05, -1.20, -1.08, METAL_L)
        for k, z in enumerate((-0.30, -1.55, -3.03)):
            rod(P, f'rail_post{s}_{k}', (s * 1.13, 2.86, z), (s * 1.13, 3.22, z), 0.018, METAL_L, METAL_L, 6)
        rod(P, f'rail{s}', (s * 1.13, 3.22, -0.28), (s * 1.13, 3.22, -3.05), 0.022, METAL_L, METAL_L, 6)
        for k in range(5):
            z = -0.10 + 0.115 * k
            box(P, f'front_vent{s}_{k}', s * 1.24, s * 1.258, 1.90, 2.28, z, z + 0.055, TYRE)
    tbox(P, 'deck_hatch', -0.45, 0.20, 2.89, 2.94, -1.55, -0.85, 0.02, RED_D, RED_D, RED_D, RED_D)
    rod(P, 'intake_pipe', (-0.55, 2.87, -2.52), (-0.55, 3.10, -2.52), 0.085, RUBBER, RUBBER, 10)
    rod(P, 'intake_cap', (-0.55, 3.07, -2.52), (-0.55, 3.22, -2.52), 0.17, METAL_D, METAL, 12)
    # rear face: radiator grille, ladder, plate
    box(P, 'radiator', -0.52, 0.30, 1.86, 2.46, -3.182, -3.16, TYRE)
    for i in range(6):
        y = 1.91 + 0.09 * i
        box(P, f'rad_bar{i}', -0.49, 0.27, y, y + 0.035, -3.194, -3.178, METAL_D)
    box(P, 'plate', -0.30, 0.14, 1.46, 1.64, -3.182, -3.16, CREAM)
    for x in (0.44, 0.76):
        box(P, f'rladder_rail{x}', x - 0.022, x + 0.022, 1.30, 3.08, -3.255, -3.22, METAL_L)
        for y in (1.50, 2.70):
            box(P, f'rladder_foot{x}_{y}', x - 0.018, x + 0.018, y, y + 0.04, -3.23, -3.15, METAL_D)
    for i in range(6):
        y = 1.45 + 0.27 * i
        box(P, f'rladder_step{i}', 0.45, 0.75, y, y + 0.035, -3.26, -3.215, METAL)


def platform(P, lod):
    box(P, 'platform', -1.02, 1.02, 1.86, 2.285, 0.50, 3.17, RED_D)
    for s in (-1, 1):
        box(P, f'deck{s}', s * 1.01, s * 1.40, 2.16, 2.262, 1.30, 3.18, METAL_D)
        rod(P, f'deck_brace{s}', (s * 0.97, 1.93, 0.80), (s * 1.30, 2.17, 1.40), 0.03, RUBBER, RUBBER, 6)
        if lod: continue
        for i in range(9):
            z = 1.38 + 0.195 * i
            box(P, f'deck_rib{s}_{i}', s * 1.04, s * 1.37, 2.256, 2.274, z, z + 0.045, METAL)
        tube_path(P, f'deck_rail_r{s}', [(s * 1.37, 2.25, 1.33), (s * 1.37, 2.96, 1.33), (s * 1.20, 2.96, 1.33), (s * 1.06, 2.25, 1.33)], 0.021, METAL_L)
        tube_path(P, f'deck_rail_f{s}', [(s * 0.93, 2.25, 3.158), (s * 0.93, 2.80, 3.158), (s * 1.37, 2.80, 3.158), (s * 1.37, 2.25, 3.158)], 0.019, METAL_L)
    for z in (2.62, 2.90):
        rod(P, f'ladder_rail{z}', (-1.36, 2.19, z), (-1.62, 0.52, z), 0.028, METAL_D, METAL_D, 6)
    for i, y in enumerate((0.58, 0.96, 1.34, 1.72)):
        xc = -1.36 - 0.26 * (2.19 - y) / 1.67
        box(P, f'ladder_step{i}', xc - 0.10, xc + 0.07, y, y + 0.04, 2.625, 2.895, METAL_L)
    rod(P, 'extinguisher', (1.20, 2.25, 1.55), (1.20, 2.63, 1.55), 0.08, RED, RED_D, 6 if lod else 10)


def cab_shell(P, lod):
    tbox(P, 'cab_base', -CAB_X - 0.02, CAB_X + 0.02, 2.278, FL, CAB_Z0 - 0.04, CAB_Z1 + 0.06, 0.03, CREAM, RED_D, RUBBER, CREAM_D)
    for s in (-1, 1):
        box(P, f'headlight{s}', s * 0.30, s * 0.60, 2.06, 2.17, 3.16, 3.205, RUBBER)
        box(P, f'headlight_lens{s}', s * 0.32, s * 0.58, 2.075, 2.155, 3.20, 3.218, LAMP)
        box(P, f'post_f{s}', s * 0.755, s * CAB_X, FL - 0.01, 3.466, CAB_Z1 - 0.10, CAB_Z1, RUBBER)
        box(P, f'post_r{s}', s * 0.755, s * CAB_X, FL - 0.01, 3.467, CAB_Z0, DOOR_Z0 - 0.004, RUBBER)
        box(P, f'post_m{s}', s * 0.778, s * 0.848, FL - 0.008, 3.46, DOOR_Z1 + 0.012, DOOR_Z1 + 0.072, RUBBER)
        box(P, f'transom{s}', s * 0.775, s * 0.846, DOOR_Y1 + 0.004, 3.38, DOOR_Z0 - 0.03, DOOR_Z1 + 0.03, RUBBER)
        box(P, f'sill_front{s}', s * 0.778, s * 0.846, FL - 0.006, FL + 0.065, DOOR_Z1 + 0.05, CAB_Z1 - 0.08, RUBBER)
    box(P, 'sill_nose', -0.77, 0.77, FL - 0.004, FL + 0.063, CAB_Z1 - 0.075, CAB_Z1 - 0.008, RUBBER)
    box(P, 'sill_back', -0.77, 0.77, FL - 0.003, FL + 0.062, CAB_Z0 + 0.008, CAB_Z0 + 0.075, RUBBER)
    box(P, 'sill_right', 0.778, 0.845, FL - 0.002, FL + 0.061, DOOR_Z0 - 0.02, DOOR_Z1 + 0.04, RUBBER)
    tbox(P, 'rail_top', -0.84, 0.84, 3.36, 3.47, CAB_Z0 + 0.012, CAB_Z1 - 0.012, 0, RUBBER, RUBBER, CREAM_D)
    tbox(P, 'roof_stripe', -0.965, 0.965, 3.445, 3.50, CAB_Z0 - 0.07, CAB_Z1 + 0.09, 0, CREAM, CREAM, CREAM_D)
    tbox(P, 'roof', -0.95, 0.95, 3.49, 3.60, CAB_Z0 - 0.06, CAB_Z1 + 0.075, 0.055, RED, RED_D, RED_D, RED)
    for s in (-1, 1):
        rod(P, f'mirror_arm{s}', (s * 0.82, 3.27, CAB_Z1 - 0.04), (s * 1.13, 3.32, CAB_Z1 + 0.03), 0.022, RUBBER, RUBBER, 6)
        tbox(P, f'mirror{s}', *span(s * 1.095, s * 1.17), 2.88, 3.37, CAB_Z1 - 0.005, CAB_Z1 + 0.12, 0, RUBBER,
             lambda k: METAL_L if k == 0 else RUBBER, RUBBER)
    rod(P, 'beacon_base', (BEACON[0], 3.57, BEACON[2]), (BEACON[0], BEACON[1] + 0.015, BEACON[2]), 0.09, RUBBER, METAL_D, 8)
    if lod: return
    tbox(P, 'roof_hatch', -0.30, 0.30, 3.59, 3.63, 2.05, 2.60, 0.015, CREAM, CREAM_D, CREAM_D)
    for s in (-1, 1):
        for k, (xa, xb) in enumerate(((0.28, 0.45), (0.62, 0.79))):
            box(P, f'worklight_f{s}_{k}', s * xa, s * xb, 3.503, 3.585, CAB_Z1 + 0.065, CAB_Z1 + 0.115, RUBBER)
            box(P, f'worklens_f{s}_{k}', s * (xa + 0.018), s * (xb - 0.018), 3.515, 3.57, CAB_Z1 + 0.11, CAB_Z1 + 0.12, LAMP)
    rod(P, 'antenna', (0.68, 3.59, 1.48), (0.72, 3.99, 1.40), 0.008, RUBBER, RUBBER, 6)
    rod(P, 'wiper_arm', (0.12, 3.35, CAB_Z1 - 0.012), (-0.18, 2.88, CAB_Z1 - 0.008), 0.011, RUBBER, RUBBER, 6)
    rod(P, 'wiper_blade', (-0.30, 3.00, CAB_Z1 - 0.006), (-0.05, 2.72, CAB_Z1 - 0.006), 0.014, RUBBER, RUBBER, 6)
    for k, y in enumerate((2.66, 3.12)):
        box(P, f'door_hinge{k}', -0.892, -0.84, y - 0.05, y + 0.05, DOOR_Z1 + 0.008, DOOR_Z1 + 0.066, METAL_D)
    tube_path(P, 'grab_door', [(-0.852, 2.62, DOOR_Z0 - 0.05), (-0.915, 2.67, DOOR_Z0 - 0.05), (-0.915, 3.18, DOOR_Z0 - 0.05), (-0.852, 3.23, DOOR_Z0 - 0.05)], 0.017, METAL_L)


def interior(P, lod):
    box(P, 'floor_mat', -0.73, 0.73, FL - 0.012, FL + 0.018, CAB_Z0 + 0.09, CAB_Z1 - 0.09, RUBBER)
    box(P, 'seat_post', -0.12, 0.12, FL + 0.004, 2.56, 2.04, 2.24, METAL_D)
    tbox(P, 'cushion', -0.25, 0.25, 2.545, 2.67, 1.93, 2.39, 0.035, WOOD, WOOD_D, WOOD_D, WOOD)
    sweep(P, 'backrest', V(0, 2.63, 1.96), V(0, 3.16, 1.83), chamf_rect(0.46, 0.12, 0.03), [(0, 1, 0), (1, 0.92, 0)],
          WOOD, WOOD_D, WOOD, ref=(1, 0, 0))
    tbox(P, 'console', 0.33, 0.66, FL + 0.005, 2.75, 1.87, 2.42, 0.03, METAL_D, RUBBER, RUBBER, METAL_D)
    tbox(P, 'dash', -0.22, 0.22, FL + 0.003, 2.64, 2.91, 3.048, 0.03, RUBBER, RUBBER, RUBBER, RUBBER)
    if lod: return
    for s in (-1, 1):
        box(P, f'armrest_post{s}', s * 0.24, s * 0.278, 2.64, 2.82, 1.98, 2.02, METAL_D)
        box(P, f'armrest{s}', s * 0.23, s * 0.305, 2.81, 2.86, 1.96, 2.28, RUBBER)
    rod(P, 'column', STEER_COL, tuple(Vector(STEER_HUB) - column_axis() * 0.035), 0.030, METAL_D, METAL_D, 8)
    rod(P, 'column_boot', tuple(Vector(STEER_COL) - column_axis() * 0.006), tuple(Vector(STEER_COL) + column_axis() * 0.13), 0.055, RUBBER, RUBBER, 8)
    for i, (x, z, top, r, knob) in enumerate(((0.43, 2.32, 2.96, 0.036, RED), (0.56, 2.16, 2.90, 0.026, SIGNAL), (0.57, 1.98, 2.86, 0.024, LAMP))):
        rod(P, f'lever{i}', (x, 2.73, z), (x, top, z + 0.03), 0.014, METAL_L, METAL_L, 6)
        rod(P, f'knob{i}', (x, top - 0.02, z + 0.028), (x, top + 0.05, z + 0.034), r, knob, knob, 8)
    rod(P, 'monitor_arm', (0.76, 2.88, 3.05), (0.55, 2.98, 2.94), 0.018, METAL_D, METAL_D, 6)
    box(P, 'monitor', 0.39, 0.66, 2.92, 3.13, 2.90, 2.96, RUBBER)
    box(P, 'screen', 0.415, 0.635, 2.942, 3.108, 2.888, 2.902, GLASS)
    for i, x in enumerate((-0.34, -0.20, 0.17)):
        sweep(P, f'pedal{i}', V(x, FL + 0.012, 2.99), V(x, 2.53, 2.92), chamf_rect(0.09, 0.028, 0.006),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_L, ref=(1, 0, 0))
    tbox(P, 'cooler', -0.70, -0.42, FL + 0.01, 2.64, 1.47, 1.76, 0.02, CREAM, CREAM_D, CREAM_D, CREAM)


def body_part(lod):
    P = Part('Body')
    chassis(P, lod); engine(P, lod); platform(P, lod); cab_shell(P, lod); interior(P, lod)
    return P


def pane(P, n, x0, x1, y0, y1, z0, z1):
    box(P, n, x0, x1, y0, y1, z0, z1, GLASS)


def body_glass():
    P = Part('Body_Glass')
    pane(P, 'windshield', -0.762, 0.762, FL + 0.055, 3.365, CAB_Z1 - 0.036, CAB_Z1 - 0.024)
    pane(P, 'rear_window', -0.762, 0.762, FL + 0.055, 3.365, CAB_Z0 + 0.024, CAB_Z0 + 0.036)
    for s in (-1, 1):
        pane(P, f'front_side{s}', s * 0.806, s * 0.818, FL + 0.057, 3.362, DOOR_Z1 + 0.066, CAB_Z1 - 0.094)
    pane(P, 'right_window', 0.806, 0.818, FL + 0.058, DOOR_Y1 + 0.006, DOOR_Z0 - 0.008, DOOR_Z1 + 0.016)
    return P


def rect_zy(z0, z1, y0, y1):
    return [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]


def door_part(lod):
    P = Part('Door_L')
    xframe(P, 'frame', -0.856, -0.790, rect_zy(DOOR_Z0, DOOR_Z1, DOOR_Y0, DOOR_Y1),
           rect_zy(DOOR_Z0 + 0.062, DOOR_Z1 - 0.062, DOOR_Y0 + 0.062, DOOR_Y1 - 0.062), RUBBER)
    if not lod: box(P, 'handle', -0.888, -0.850, 2.86, 2.90, DOOR_Z0 + 0.012, DOOR_Z0 + 0.17, METAL_L)
    return P


def door_glass():
    P = Part('Door_L_Glass')
    pane(P, 'door_pane', -0.829, -0.817, DOOR_Y0 + 0.05, DOOR_Y1 - 0.05, DOOR_Z0 + 0.05, DOOR_Z1 - 0.05)
    return P


def steering_wheel(lod):
    P = Part('SteeringWheel')
    a = column_axis(); c = Vector(STEER_HUB)
    ring_wheel(P, 'rim', c, a, 0.165, 0.018, RUBBER, 14 if not lod else 8)
    e1 = Vector((1, 0, 0)); e2 = a.cross(e1)
    rod(P, 'spoke_bar', c - e1 * 0.160, c + e1 * 0.160, 0.012, METAL_D, METAL_D, 6)
    rod(P, 'spoke_low', c, c - e2 * 0.160, 0.0105, METAL_D, METAL_D, 6)
    rod(P, 'boss', c - a * 0.045, c + a * 0.022, 0.040, METAL_D, RED, 8)
    return P


def beacon_part(lod):
    P = Part('Beacon')
    x, y, z = BEACON
    rod(P, 'dome', (x, y, z), (x, y + 0.13, z), 0.072, SIGNAL, SIGNAL, 8 if lod else 10)
    box(P, 'reflector', x - 0.077, x + 0.014, y + 0.022, y + 0.098, z - 0.013, z + 0.013, LAMP)
    rod(P, 'cap', (x, y + 0.12, z), (x, y + 0.155, z), 0.052, RUBBER, RUBBER, 8)
    return P


# ---------------- feeder, feed rolls ----------------
def ring_c(z, yc, w, h, c):
    return [V(x, yc + y, z) for x, y in chamf_rect(w, h, c)]


def feeder_part(lod):
    P = Part('Feeder')
    fy, fz = FEEDER_FRONT
    rings = [ring_c(FEEDER_PIV[2], 1.40, 1.50, 0.70, 0.06), ring_c(fz - 0.10, fy, 1.60, 0.90, 0.06), ring_c(fz, fy, 1.60, 0.90, 0.06),
             ring_c(fz, fy, 1.40, 0.70, 0.02), ring_c(fz - 0.25, fy, 1.40, 0.70, 0.02)]
    outer = {3: RED, 2: RED, 4: RED, 1: RED_D, 5: RED_D, 0: RED_D, 6: RED_D, 7: RUBBER}
    P.loft('feeder', rings, lambda j, k: outer[k] if j < 2 else (RED_D if j == 2 else METAL_D), RED_D, TYRE)
    for s in (-1, 1):
        box(P, f'eye{s}', s * 0.50, s * 0.60, 0.40, 0.56, 2.56, 2.68, METAL_D)
    if lod: return P
    for s in (-1, 1):
        rod(P, f'roll_bearing{s}', (s * 0.76, 0.935, ROLL_Z), (s * 0.835, 0.935, ROLL_Z), 0.085, METAL_D, METAL_L, 10)
        rod(P, f'roll_drive{s}', (s * 0.76, 0.665, ROLL_Z), (s * 0.828, 0.665, ROLL_Z), 0.07, METAL, METAL_D, 10)
    return P


def roll_part(nm, y, lod):
    """ribbed feed roll in the mouth of the channel, axis X"""
    P = Part(nm)
    rod(P, 'drum', (-0.69, y, ROLL_Z), (0.69, y, ROLL_Z), 0.078, METAL_D, METAL, 6 if lod else 10)
    count = 4 if lod else 8
    for k in range(count):
        t = 2 * math.pi * k / count
        rod(P, f'rib{k}', xz_pt(y, ROLL_Z, 0.090, t, -0.66 + 0.002 * k), xz_pt(y, ROLL_Z, 0.090, t, 0.66 - 0.002 * k), 0.019, METAL_L, METAL_L, 4)
    return P, (0, y, ROLL_Z)


# ---------------- spout ----------------
def spout_part(lod):
    P = Part('Spout')
    pts = [V(0, y, z) for y, z in SPOUT_PTS]
    path_sweep(P, 'tube', pts, (1, 0, 0), octo(0.262), lambda j, k: RED if math.sin(math.pi / 8 + (k + 0.5) * math.pi / 4) > -0.2 else RED_D, RED_D)
    rod(P, 'collar', (0, 2.985, SPOUT_PIV[2]), (0, 3.21, SPOUT_PIV[2]), 0.37, METAL, METAL, 8 if lod else 16)
    bands = [(pts[1], (pts[2] - pts[0]).normalized()), (pts[4], (pts[5] - pts[3]).normalized())]
    for i, (c, t) in enumerate(bands):
        path_sweep(P, f'band{i}', [c - t * 0.045, c + t * 0.045], (1, 0, 0), octo(0.295), METAL, METAL)
    if lod: return P
    ring_wheel(P, 'gear', (0, 3.055, SPOUT_PIV[2]), (0, 1, 0), 0.40, 0.028, METAL_D, 20)
    for k in range(20):
        t = 2 * math.pi * k / 20
        u = V(math.cos(t), 0, math.sin(t)); c = V(0, 3.055, SPOUT_PIV[2])
        rod(P, f'tooth{k}', c + u * 0.415, c + u * 0.468, 0.022, METAL_D, METAL_D, 4)
    # hydraulic hose and a wear strip along the back of the arch, lamp near the end
    tube_path(P, 'hose', [(0.285, 3.25, 0.22), (0.285, 3.92, 0.20), (0.285, 4.45, -0.22), (0.285, 4.57, -1.00), (0.285, 4.47, -1.74)], 0.022, RUBBER)
    box(P, 'ram_lug', -0.07, 0.07, 4.74, 4.848, -1.69, -1.57, METAL_D)
    box(P, 'lamp_housing', -0.36, -0.25, 4.47, 4.59, -1.68, -1.55, RUBBER)
    box(P, 'lamp_lens', -0.345, -0.265, 4.485, 4.575, -1.70, -1.675, LAMP)
    return P


def tip_part(lod):
    P = Part('Spout_Tip')
    _, ty, tz = TIP_PIV
    path_sweep(P, 'hood', [V(0, ty + 0.03, tz + 0.02), V(0, ty - 0.02, tz - 0.25), V(0, ty - 0.22, tz - 0.50)], (1, 0, 0), octo(0.245),
               lambda j, k: METAL if j == 0 else METAL_L, METAL_D)
    rod(P, 'hinge', (-0.31, ty, tz), (0.31, ty, tz), 0.05, METAL_D, METAL_D, 6 if lod else 8)
    box(P, 'ram_horn', -0.055, 0.055, ty + 0.19, ty + 0.31, tz - 0.23, tz - 0.12, METAL_D)
    return P


# ---------------- panels, drives ----------------
def panel_part(s, tag, lod):
    P = Part('Panel_' + tag)
    z0, z1, y0, y1 = -2.662, -1.038, 1.758, 2.575
    xframe(P, 'frame', s * 1.252, s * 1.296, rect_zy(z0, z1, y0, y1), rect_zy(z0 + 0.09, z1 - 0.09, y0 + 0.09, y1 - 0.09), RED)
    count = 3 if lod else 5
    for i in range(count):
        y = y0 + 0.125 + (y1 - y0 - 0.25) * i / max(1, count - 1) - 0.027
        box(P, f'louvre{i}', s * 1.256, s * 1.284, y, y + (0.09 if lod else 0.054), z0 + 0.075, z1 - 0.075, METAL_D)
    if not lod: box(P, 'latch', s * 1.288, s * 1.325, y0 + 0.022, y0 + 0.068, -1.94, -1.76, RUBBER)
    return P


def pulley_part(s, tag, lod):
    P = Part('Pulley_' + tag)
    x, y, z = s * PULLEY[0], PULLEY[1], PULLEY[2]
    ring_wheel(P, 'rim', (x, y, z), (1, 0, 0), 0.26, 0.030, METAL_D, 8 if lod else 18)
    rod(P, 'hub', (s * 1.065, y, z), (s * 1.19, y, z), 0.075, METAL, SIGNAL, 6 if lod else 10)
    for k in range(2 if lod else 3):
        t = math.pi * k / (2 if lod else 3) + 0.3
        u = V(0, math.cos(t), math.sin(t)) * 0.248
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
    if not lod: ring_wheel(P, 'mid', (x, y + 0.004, z), (0, 1, 0), 0.24, 0.012, METAL, 14)
    return P


def steer_part(s, tag, lod):
    P = Part('Steer_' + tag)
    y, z = WR['y'], WR['z']
    box(P, 'knuckle', s * (KING_X - 0.05), s * (KING_X + 0.075), y - 0.095, y + 0.095, z - 0.085, z + 0.085, METAL_D)
    rod(P, 'spindle', (s * KING_X, y, z), (s * 1.16, y, z), 0.065, METAL, METAL, 6 if lod else 8)
    return P


def wheel_part(nm, W, s, lod):
    P = Part(nm); c = (s * W['x'], W['y'], W['z'])
    wheel(P, c, W['d'], W['w'], W['lugs'], outer=s, lug_h=W['lug_h'], lod=lod)
    return P, c


def specs(lod):
    out = [PartSpec(body_part(lod)), PartSpec(feeder_part(lod), FEEDER_PIV), PartSpec(door_part(lod), DOOR_PIV)]
    if not lod:
        out.append(PartSpec(body_glass(), (0, 0, 0), glass=True))
        out.append(PartSpec(door_glass(), DOOR_PIV, glass=True))
    out.append(PartSpec(steering_wheel(lod), STEER_HUB))
    out.append(PartSpec(beacon_part(lod), BEACON))
    out.append(PartSpec(spout_part(lod), SPOUT_PIV))
    out.append(PartSpec(tip_part(lod), TIP_PIV, parent=None if lod else 'Spout'))
    out.append(PartSpec(screen_part(lod), SCREEN))
    for nm, y in ROLLS:
        P, piv = roll_part(nm, y, lod); out.append(PartSpec(P, piv, parent=None if lod else 'Feeder'))
    rams = []
    for tag, s in (('L', -1), ('R', 1)):
        out.append(PartSpec(panel_part(s, tag, lod), (s * PANEL_PIV[0], PANEL_PIV[1], PANEL_PIV[2])))
        P, piv = pulley_part(s, tag, lod); out.append(PartSpec(P, piv))
        rams.append((tag, (s * CYL_A[0], CYL_A[1], CYL_A[2]), (s * ROD_B[0], ROD_B[1], ROD_B[2]), None, 'Feeder', 0.052))
    rams.append(('Tip', TIP_A, TIP_B, 'Spout', 'Spout_Tip', 0.030))
    add_rams(out, rams, lod)
    for tag, s in (('FL', -1), ('FR', 1)):
        P, c = wheel_part('Wheel_' + tag, WF, s, lod); out.append(PartSpec(P, c))
    for tag, s in (('RL', -1), ('RR', 1)):
        out.append(PartSpec(steer_part(s, tag, lod), (s * KING_X, WR['y'], WR['z'])))
        P, c = wheel_part('Wheel_' + tag, WR, s, lod); out.append(PartSpec(P, c, parent=None if lod else 'Steer_' + tag))
    return out


EMPTIES = [('Feeder_Front', 'Feeder', V(0, *FEEDER_FRONT)), ('Spout_Out', 'Spout_Tip', V(*SPOUT_OUT)), ('Seat', None, V(*SEAT))]

m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=11000)
print('== travel')
for tag in ('RL', 'RR'):
    travel_check(m, 'Steer_' + tag, (0, 1, 0), (-28, 28), ['Body', 'Panel_L', 'Panel_R'], 'steering')
travel_check(m, 'Door_L', (0, 1, 0), (10, 30, 55, 85), ['Body', 'Body_Glass'], 'open')
travel_check(m, 'Feeder', (1, 0, 0), (-8, 6), ['Wheel_FL', 'Wheel_FR'], 'lift / lower')
travel_check(m, 'Spout', (0, 1, 0), (-90, -45, 45, 90), ['Body', 'Body_Glass', 'Beacon', 'Screen_Rotor'], 'swing')
travel_check(m, 'Spout_Tip', (1, 0, 0), (-25, 20), ['Spout'], 'hood')
travel_check(m, 'Panel_L', (0, 0, 1), (-30, -65), ['Body', 'Pulley_L', 'Wheel_RL'], 'open')
travel_check(m, 'Panel_R', (0, 0, 1), (30, 65), ['Body', 'Pulley_R', 'Wheel_RR'], 'open')
run_checks(m, ID)
