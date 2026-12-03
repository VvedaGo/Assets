# TRC-01 Tractor_Cab (FMS_Mach_Tractor_Cab) - FarmMachinery pack, deep rework 2026-12-03 (REWORK_LITE.md).
# One command builds LOD0 and LOD1:
#   blender --background --factory-startup --python build.py -- build|export
#   build  = geometry + printed checks + check renders to %TEMP%/farmmachinery_check/TRC-01/
#   export = build + FBX (with *_Low1 nodes) + collection-only .blend + preview + FBX re-import verify
# Geometry in UNITY coordinates (x right, y up, z forward). Root on the ground at the footprint centre.
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *

ID, NAME = 'TRC-01', PREFIX + 'Tractor_Cab'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
CHECK_DIR = os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID)

# ---------------- design numbers ----------------
WF = dict(d=1.10, w=0.45, y=0.55, x=0.95, z=1.35, lugs=11, lug_h=0.085)
WR = dict(d=1.70, w=0.60, y=0.85, x=0.90, z=-1.00, lugs=14, lug_h=0.11)
CAB_X = 0.55
CAB_Z0, CAB_Z1 = -1.20, 0.30
DOOR_Z0, DOOR_Z1 = -0.50, 0.19                     # door rear edge / hinge (front edge)
FLOOR = 1.40
LINK_PIV = (0.60, -1.45)                           # lower-link pivot axis (y, z), axis X
LINK_PIN = (0.45, 0.60, -2.00)                     # lower-link pins -> Link3P_Rear
PTO = (0.70, -2.00)
HITCH = (0.55, -2.15)
TOPLINK_PIV, TOPLINK_END = (0.0, 1.15, -1.76), (0.0, 1.27, -2.165)
CYL_TOP, ROD_BOT = (0.452, 1.20, -1.60), (0.488, 0.625, -1.725)     # |x|, mirrored per side
FRONT_Z = 2.21
SEAT = (0.0, 1.66, -0.70)
DOOR_PIV = (-0.50, 1.41, DOOR_Z1)
STEER_COL = (0.0, 1.55, 0.12)                      # column foot
STEER_HUB = (0.0, 1.96, -0.17)                     # steering wheel centre
BEACON = (-0.42, 2.915, -1.05)


def column_axis():
    return (Vector(STEER_HUB) - Vector(STEER_COL)).normalized()


# ---------------- body ----------------
def chassis_and_engine(P, lod):
    box(P, 'chassis', -0.28, 0.28, 0.52, 0.98, -1.15, 1.95, RUBBER)
    box(P, 'cab_under', -0.50, 0.50, 0.62, 1.30, CAB_Z0, CAB_Z1, RUBBER)
    box(P, 'rear_housing', -0.40, 0.40, 0.50, 1.30, -1.78, -1.10, RUBBER)
    box(P, 'front_axle', -0.62, 0.62, 0.485, 0.585, WF['z'] - 0.05, WF['z'] + 0.05, RUBBER)
    for s in (-1, 1):
        rod(P, f'axle_end{s}', (s * 0.54, WF['y'], WF['z']), (s * 0.69, WF['y'], WF['z']), 0.095, METAL_D, METAL)
        rod(P, f'rear_axle{s}', (s * 0.26, WR['y'], WR['z']), (s * 0.66, WR['y'], WR['z']), 0.13, RUBBER, METAL_D)
    if lod: return
    # engine block under the bonnet with sump ribs, manifold and hoses
    box(P, 'engine', -0.33, 0.33, 0.66, 0.955, 0.78, 1.74, METAL_D)
    for i, z in enumerate((0.88, 1.10, 1.52, 1.66)):
        box(P, f'engine_rib{i}', -0.355, 0.355, 0.70, 0.90, z - 0.035, z + 0.035, METAL)
    box(P, 'sump', -0.22, 0.22, 0.44, 0.53, 0.55, 1.05, RUBBER)
    for s in (-1, 1):
        tube_path(P, f'manifold{s}', [(s * 0.35, 0.86, 0.80), (s * 0.37, 0.86, 1.60), (s * 0.30, 0.97, 1.72)], 0.032, METAL_L)
    rod(P, 'tie_rod', (-0.56, 0.50, 1.22), (0.56, 0.50, 1.22), 0.022, METAL_L, METAL_L, 6)
    for s in (-1, 1):
        rod(P, f'tie_arm{s}', (s * 0.55, 0.50, 1.215), (s * 0.60, 0.53, 1.32), 0.025, METAL_D, METAL_D, 6)


def bonnet(P, lod):
    tbox(P, 'bonnet', -0.42, 0.42, 0.95, 1.85, 0.22, 2.00, 0.09, RED, RED_D, RED_D, RED)
    box(P, 'grille', -0.34, 0.34, 1.00, 1.58, 1.99, 2.032, TYRE)
    if not lod:
        for i in range(7):
            x = -0.27 + 0.09 * i
            box(P, f'grille_bar{i}', x - 0.017, x + 0.017, 1.04, 1.54, 2.025, 2.058, METAL_D)
        box(P, 'grille_rim', -0.36, 0.36, 1.56, 1.605, 1.995, 2.066, METAL_L)
        box(P, 'bonnet_seam', -0.045, 0.045, 1.84, 1.862, 0.62, 1.96, RED_D)
        for k, z in enumerate((0.78, 0.93, 1.08, 1.23)):          # fuller cap and bonnet latches
            for s in (-1, 1):
                box(P, f'louvre{s}_{k}', s * 0.405, s * 0.432, 1.16, 1.45, z - 0.028, z + 0.028, RUBBER)
        for s in (-1, 1):
            box(P, f'latch{s}', s * 0.41, s * 0.44, 1.52, 1.597, 1.74, 1.82, METAL_L)
        rod(P, 'filler', (0.20, 1.80, 1.62), (0.20, 1.885, 1.62), 0.065, METAL_L, METAL)
    for s in (-1, 1):
        box(P, f'stripe{s}', s * 0.412, s * 0.428, 1.54, 1.60, 0.34, 1.90, CREAM)
        if lod:
            box(P, f'headlight{s}', s * 0.17, s * 0.33, 1.64, 1.76, 1.99, 2.045, LAMP)
        else:
            rod(P, f'lamp_rim{s}', (s * 0.24, 1.70, 1.985), (s * 0.24, 1.70, 2.050), 0.075, METAL_L, METAL_L, 10)
            rod(P, f'lamp{s}', (s * 0.24, 1.70, 2.040), (s * 0.24, 1.70, 2.068), 0.052, LAMP, LAMP, 10)
    box(P, 'weight_bar', -0.40, 0.40, 0.60, 0.82, 1.85, 2.00, METAL_D)
    if lod:
        box(P, 'weights', -0.41, 0.41, 0.55, 0.88, 1.98, FRONT_Z, METAL)
    else:
        for i in range(5):
            x = -0.34 + 0.17 * i
            tbox(P, f'weight{i}', x - 0.074, x + 0.074, 0.55, 0.88, 1.98, FRONT_Z - 0.012, 0.035, METAL, METAL, METAL_D)
        rod(P, 'tow_pin', (-0.43, 0.72, 2.10), (0.43, 0.72, 2.10), 0.022, METAL_L, METAL_D, 6)
        box(P, 'tow_lip', -0.07, 0.07, 0.60, 0.66, 2.17, FRONT_Z, METAL_D)


def sides(P, lod):
    tbox(P, 'tank', -0.62, -0.27, 0.62, 1.02, 0.31, 0.72, 0.05, RED_D, RED_D, RUBBER)
    tbox(P, 'battery', 0.27, 0.60, 0.62, 0.93, 0.33, 0.70, 0.04, RUBBER, RUBBER, RUBBER)
    # exhaust on the right of the bonnet: muffler, pipe, bent tip
    rod(P, 'muffler', (0.28, 1.80, 0.43), (0.28, 2.30, 0.43), 0.085, METAL_D, METAL, 8 if lod else 10)
    rod(P, 'pipe', (0.28, 2.28, 0.43), (0.28, 2.68, 0.43), 0.048, METAL, METAL_D, 6 if lod else 8)
    rod(P, 'pipe_tip', (0.28, 2.65, 0.425), (0.28, 2.76, 0.52), 0.050, METAL, RUBBER, 6 if lod else 8)
    if lod: return
    for k, y in enumerate((1.92, 2.06, 2.20)):
        rod(P, f'shield{k}', (0.28, y - 0.016, 0.43), (0.28, y + 0.016, 0.43), 0.102, METAL_L, METAL_L, 10)
    rod(P, 'intake', (-0.27, 1.80, 0.45), (-0.27, 2.12, 0.45), 0.048, RUBBER, RUBBER, 8)
    rod(P, 'intake_cap', (-0.27, 2.09, 0.45), (-0.27, 2.19, 0.45), 0.092, METAL_D, METAL, 10)
    rod(P, 'tank_cap', (-0.50, 1.00, 0.42), (-0.50, 1.07, 0.42), 0.055, METAL_L, METAL, 8)
    for z in (0.37, 0.66):
        box(P, f'tank_strap{z}', -0.633, -0.26, 0.74, 0.80, z - 0.02, z + 0.02, METAL_D)
    for x in (0.34, 0.52):
        rod(P, f'terminal{x}', (x, 0.92, 0.50), (x, 0.965, 0.50), 0.022, SIGNAL if x < 0.4 else METAL_L, METAL, 6)


def cab_shell(P, lod):
    tbox(P, 'cab_base', -0.545, 0.545, 1.28, FLOOR, CAB_Z0 - 0.04, CAB_Z1 + 0.04, 0, CREAM, CREAM, CREAM_D)
    for s in (-1, 1):
        box(P, f'pillar_f{s}', s * 0.468, s * CAB_X, 1.39, 2.60, CAB_Z1 - 0.072, CAB_Z1, RED)
        box(P, f'pillar_r{s}', s * 0.468, s * CAB_X, 1.39, 2.60, CAB_Z0, CAB_Z0 + 0.085, RED)
        box(P, f'pillar_b{s}', s * 0.472, s * 0.544, 1.39, 2.60, DOOR_Z0 - 0.068, DOOR_Z0 + 0.0015, RED)
        if not lod:                                      # door hinge leaves stay on the pillar
            for y in (1.62, 2.34):
                box(P, f'hinge{s}_{y}', s * 0.545, s * 0.568, y - 0.05, y + 0.05, DOOR_Z1 + 0.008, CAB_Z1 - 0.02, METAL_D)
        box(P, f'rail_side{s}', s * 0.475, s * 0.527, 1.395, 1.475, CAB_Z0 + 0.06, DOOR_Z0 - 0.03, RED)
    box(P, 'rail_front', -0.48, 0.48, 1.395, 1.475, CAB_Z1 - 0.055, CAB_Z1 - 0.008, RED)
    box(P, 'rail_rear', -0.48, 0.48, 1.395, 1.475, CAB_Z0 + 0.008, CAB_Z0 + 0.055, RED)
    tbox(P, 'rail_top', -0.53, 0.53, 2.55, 2.68, CAB_Z0 + 0.012, CAB_Z1 - 0.012, 0, RED, RED_D, CREAM_D)
    tbox(P, 'roof', -0.62, 0.62, 2.66, 2.90, CAB_Z0 - 0.08, CAB_Z1 + 0.10, 0.085, RED, RED_D, RED_D, RED)
    door_frame(P, 1, 'door_R', lod)                                # static right door
    for s in (-1, 1):
        xprism(P, f'door_fill{s}', s * 0.484, s * 0.506, DOOR_FILL, RED_D)
    if lod: return
    tbox(P, 'roof_hatch', -0.24, 0.24, 2.89, 2.925, -0.72, -0.28, 0.012, CREAM, CREAM_D, CREAM_D)
    for s in (-1, 1):
        for tag, z0, z1, face in (('f', CAB_Z1 + 0.075, CAB_Z1 + 0.145, 2), ('r', CAB_Z0 - 0.125, CAB_Z0 - 0.055, 0)):
            tbox(P, f'worklight_{tag}{s}', *span(s * 0.33, s * 0.50), 2.695, 2.79, z0, z1, 0, RUBBER,
                 lambda k, face=face: LAMP if k == face else RUBBER, RUBBER)
    # wiper on the windshield
    rod(P, 'wiper_arm', (0.10, 1.46, 0.292), (-0.20, 2.00, 0.296), 0.010, RUBBER, RUBBER, 6)
    rod(P, 'wiper_blade', (-0.30, 1.86, 0.297), (-0.08, 2.14, 0.297), 0.013, RUBBER, RUBBER, 6)


# the door and its glass follow the rear mudguard: the lower rear corner is cut diagonally, so the front-hinged door swings
# clear of the guard at any angle. Polygons are [(z, y)].
DOOR_OUT = [(0.19, 1.412), (-0.030, 1.412), (-0.220, 1.665), (-0.50, 1.875), (-0.50, 2.544), (0.19, 2.544)]
DOOR_IN = [(0.135, 1.472), (0.000, 1.472), (-0.188, 1.725), (-0.445, 1.918), (-0.445, 2.484), (0.135, 2.484)]
DOOR_PANE = [(0.145, 1.462), (-0.005, 1.462), (-0.196, 1.718), (-0.455, 1.912), (-0.455, 2.494), (0.145, 2.494)]
DOOR_FILL = [(-0.036, 1.397), (-0.226, 1.652), (-0.506, 1.866), (-0.506, 1.397)]


def door_frame(P, s, tag, lod):
    """cab door frame (s = -1 left, +1 right) with handle and hinges; the pane is a *_Glass part"""
    xframe(P, f'{tag}_frame', s * 0.468, s * 0.532, DOOR_OUT, DOOR_IN, RED)
    if lod: return
    box(P, f'{tag}_handle', s * 0.520, s * 0.566, 1.935, 1.970, -0.480, -0.345, RUBBER)


def interior(P, lod):
    box(P, 'floor_mat', -0.462, 0.462, FLOOR - 0.012, FLOOR + 0.018, CAB_Z0 + 0.05, CAB_Z1 - 0.05, RUBBER)
    # seat: pedestal, cushion, raked back, headrest, armrests
    box(P, 'seat_post', -0.11, 0.11, FLOOR + 0.004, 1.60, -0.80, -0.60, METAL_D)
    tbox(P, 'cushion', -0.23, 0.23, 1.58, 1.70, -0.92, -0.46, 0.035, WOOD, WOOD_D, WOOD_D, WOOD)
    sweep(P, 'backrest', V(0, 1.66, -0.89), V(0, 2.20, -1.01), chamf_rect(0.42, 0.11, 0.03), [(0, 1, 0), (1, 0.92, 0)],
          WOOD, WOOD_D, WOOD, ref=(1, 0, 0))
    # dashboard with hood and the instrument face towards the driver
    tbox(P, 'dash', -0.40, 0.40, FLOOR + 0.003, 1.76, 0.06, 0.265, 0.06, RUBBER, RUBBER, RUBBER, RUBBER)
    if lod: return
    sweep(P, 'headrest', V(0, 2.18, -1.006), V(0, 2.33, -1.04), chamf_rect(0.24, 0.10, 0.03), [(0, 1, 0), (1, 0.85, 0)],
          WOOD_D, WOOD_D, WOOD_D, ref=(1, 0, 0))
    for s in (-1, 1):
        box(P, f'armrest_post{s}', s * 0.225, s * 0.262, 1.66, 1.85, -0.86, -0.82, METAL_D)
        box(P, f'armrest{s}', s * 0.215, s * 0.285, 1.84, 1.885, -0.88, -0.58, RUBBER)
    box(P, 'cluster', -0.17, 0.17, 1.72, 1.86, 0.055, 0.12, METAL_D)
    for i, (x, slot) in enumerate(((-0.095, CREAM), (0.0, CREAM), (0.095, SIGNAL))):
        rod(P, f'dial{i}', (x, 1.79, 0.062), (x, 1.79, 0.043), 0.038, slot, slot, 10)
    rod(P, 'column', STEER_COL, tuple(Vector(STEER_HUB) - column_axis() * 0.035), 0.028, METAL_D, METAL_D)
    # right-hand console with two levers and a throttle
    tbox(P, 'console', 0.27, 0.458, FLOOR + 0.005, 1.76, -0.86, -0.40, 0.025, METAL_D, RUBBER, RUBBER, METAL_D)
    for i, (x, z, lean, knob) in enumerate(((0.32, -0.50, 0.05, RED), (0.41, -0.55, 0.03, SIGNAL), (0.36, -0.68, -0.02, LAMP))):
        top = (x, 1.97 - 0.03 * i, z + lean)
        rod(P, f'lever{i}', (x, 1.74, z), top, 0.013, METAL_L, METAL_L, 6)
        rod(P, f'knob{i}', (top[0], top[1] - 0.015, top[2]), (top[0], top[1] + 0.035, top[2]), 0.028, knob, knob, 8)
    for i, x in enumerate((-0.27, -0.14, 0.17)):
        sweep(P, f'pedal{i}', V(x, FLOOR + 0.012, 0.02), V(x, 1.51, -0.035), chamf_rect(0.085, 0.028, 0.006),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_L, ref=(1, 0, 0))
    box(P, 'rear_shelf', -0.47, 0.47, 1.60, 1.63, CAB_Z0 + 0.05, CAB_Z0 + 0.13, METAL_D)
    box(P, 'toolbox', -0.44, -0.20, 1.625, 1.75, CAB_Z0 + 0.052, CAB_Z0 + 0.128, RED)


def exterior_fittings(P, lod):
    for s in (-1, 1):
        # mirrors on two-bar arms
        rod(P, f'mirror_arm{s}', (s * 0.53, 2.46, CAB_Z1 - 0.035), (s * 0.80, 2.50, CAB_Z1 + 0.06), 0.020, RUBBER, RUBBER, 6)
        tbox(P, f'mirror{s}', *span(s * 0.775, s * 0.845), 2.12, 2.53, CAB_Z1 + 0.025, CAB_Z1 + 0.115, 0, RUBBER,
             lambda k: METAL_L if k == 0 else RUBBER, RUBBER)
        if not lod:
            rod(P, f'mirror_arm_low{s}', (s * 0.53, 2.12, CAB_Z1 - 0.035), (s * 0.80, 2.17, CAB_Z1 + 0.06), 0.016, RUBBER, RUBBER, 6)
        # rear mudguards joined to the cab, lamps
        arch(P, f'fender_r{s}', WR['z'], WR['y'], 1.02, 0.075, s * 0.54, s * 1.20, (25, 55, 85, 115, 155) if not lod else (25, 65, 115, 155))
        box(P, f'fender_r_join{s}', s * 0.50, s * 0.555, 1.30, 1.80, CAB_Z0 + 0.05, DOOR_Z0 - 0.02, RED_D)
        box(P, f'mudflap{s}', s * 0.74, s * 1.17, 0.97, 1.28, -0.095, -0.05, RUBBER)
        if not lod:
            box(P, f'tail_housing{s}', s * 0.80, s * 1.12, 1.20, 1.35, -1.975, -1.90, RUBBER)
            box(P, f'tail_stop{s}', s * 0.98, s * 1.095, 1.222, 1.328, -1.995, -1.97, RED)
            box(P, f'tail_turn{s}', s * 0.84, s * 0.955, 1.222, 1.328, -1.993, -1.97, SIGNAL)
            box(P, f'turn_f{s}', s * 1.13, s * 1.195, 1.74, 1.82, -0.72, -0.60, SIGNAL)
        # ladder: two stringers hung from the cab underframe and three treads
        for z in (-0.095, 0.205):
            box(P, f'stringer{s}_{z}', s * 0.605, s * 0.645, 0.496, 1.30, z - 0.014, z + 0.014, METAL_D)
            box(P, f'hanger{s}_{z}', s * 0.48, s * 0.63, 1.20, 1.255, z - 0.012, z + 0.012, METAL_D)
        for i, (y, xo) in enumerate(((0.50, 0.86), (0.78, 0.81), (1.06, 0.76))):
            box(P, f'tread{s}_{i}', s * 0.55, s * xo, y, y + 0.045, -0.10, 0.21, RUBBER, METAL_D)
        if not lod:
            # grab rails: along the B pillar and along the front pillar
            tube_path(P, f'grab_b{s}', [(s * 0.535, 1.90, DOOR_Z0 - 0.036), (s * 0.60, 1.95, DOOR_Z0 - 0.036),
                                       (s * 0.60, 2.34, DOOR_Z0 - 0.036), (s * 0.535, 2.39, DOOR_Z0 - 0.036)], 0.017, METAL_L)
            tube_path(P, f'grab_a{s}', [(s * 0.535, 1.50, CAB_Z1 - 0.045), (s * 0.59, 1.55, CAB_Z1 - 0.045),
                                       (s * 0.59, 1.98, CAB_Z1 - 0.045), (s * 0.535, 2.03, CAB_Z1 - 0.045)], 0.015, METAL_L)
    # beacon base
    rod(P, 'beacon_base', (BEACON[0], 2.87, BEACON[2]), (BEACON[0], BEACON[1] + 0.012, BEACON[2]), 0.082, RUBBER, METAL_D, 8)


def rear_end(P, lod):
    box(P, 'toplink_bracket', -0.10, 0.10, 1.05, 1.25, -1.80, -1.70, METAL)
    rod(P, 'pto', (0, PTO[0], -1.76), (0, PTO[0], PTO[1]), 0.05, METAL_D, METAL_L)
    for s in (-1, 1):
        box(P, f'cyl_bracket{s}', s * 0.38, s * 0.47, 1.17, 1.245, -1.64, -1.558, METAL_D)
    # drawbar fork for the shared eye (CATALOG item 6)
    box(P, 'drawbar', -0.08, 0.08, 0.42, 0.52, -1.99, -1.70, METAL)
    box(P, 'fork_front', -0.09, 0.09, 0.405, 0.645, HITCH[1] + 0.125, HITCH[1] + 0.175, METAL)
    box(P, 'fork_bottom', -0.092, 0.092, 0.40, 0.46, -FRONT_Z, HITCH[1] + 0.13, METAL)
    box(P, 'fork_top', -0.091, 0.091, 0.64, 0.70, -FRONT_Z, HITCH[1] + 0.12, METAL)
    rod(P, 'fork_pin', (0, 0.38, HITCH[1]), (0, 0.72, HITCH[1]), 0.03, METAL_D, METAL_L)
    if lod: return
    rod(P, 'pin_head', (0, 0.718, HITCH[1]), (0, 0.745, HITCH[1]), 0.05, RED, RED, 8)
    rod(P, 'pto_guard', (0, PTO[0], -1.775), (0, PTO[0], -1.87), 0.095, SIGNAL, METAL_D, 10)
    box(P, 'coupler_block', 0.13, 0.30, 0.90, 1.07, -1.815, -1.76, METAL_D)
    for i, x in enumerate((0.165, 0.215, 0.265)):
        rod(P, f'coupler{i}', (x, 0.985, -1.81), (x, 0.985, -1.855), 0.02, (RED, SIGNAL, LAMP)[i], METAL_L, 6)
    box(P, 'plate', -0.17, 0.17, 1.30, 1.43, -1.80, -1.775, CREAM)
    box(P, 'plate_bracket', -0.03, 0.03, 1.24, 1.32, -1.79, -1.765, METAL_D)


def body_part(lod):
    P = Part('Body')
    chassis_and_engine(P, lod); bonnet(P, lod); sides(P, lod); cab_shell(P, lod); interior(P, lod)
    exterior_fittings(P, lod); rear_end(P, lod)
    return P


def pane(P, n, x0, x1, y0, y1, z0, z1):
    box(P, n, x0, x1, y0, y1, z0, z1, GLASS)


def body_glass():
    P = Part('Body_Glass')
    pane(P, 'windshield', -0.475, 0.475, 1.47, 2.56, CAB_Z1 - 0.034, CAB_Z1 - 0.022)
    pane(P, 'rear_window', -0.475, 0.475, 1.47, 2.56, CAB_Z0 + 0.022, CAB_Z0 + 0.034)
    for s in (-1, 1):
        pane(P, f'quarter{s}', s * 0.494, s * 0.506, 1.47, 2.56, CAB_Z0 + 0.07, DOOR_Z0 - 0.06)
    xprism(P, 'door_R_pane', 0.494, 0.506, DOOR_PANE, GLASS)
    return P


def door_part(lod):
    P = Part('Door_L')
    door_frame(P, -1, 'door_L', lod)
    return P


def door_glass():
    P = Part('Door_L_Glass')
    xprism(P, 'door_L_pane', -0.506, -0.494, DOOR_PANE, GLASS)
    return P


def steering_wheel(lod):
    P = Part('SteeringWheel')
    a = column_axis(); c = Vector(STEER_HUB)
    ring_wheel(P, 'rim', c, a, 0.165, 0.017, RUBBER, 14 if not lod else 8)
    e1 = Vector((1, 0, 0)); e2 = a.cross(e1)
    rod(P, 'spoke_bar', c - e1 * 0.160, c + e1 * 0.160, 0.011, METAL_D, METAL_D, 6)
    rod(P, 'spoke_low', c, c - e2 * 0.160, 0.0095, METAL_D, METAL_D, 6)
    rod(P, 'boss', c - a * 0.045, c + a * 0.022, 0.036, METAL_D, RED, 8)
    return P


def beacon_part(lod):
    P = Part('Beacon')
    x, y, z = BEACON
    rod(P, 'dome', (x, y, z), (x, y + 0.105, z), 0.062, SIGNAL, SIGNAL, 8 if lod else 10)
    box(P, 'reflector', x - 0.066, x + 0.012, y + 0.015, y + 0.085, z - 0.012, z + 0.012, LAMP)
    rod(P, 'cap', (x, y + 0.095, z), (x, y + 0.12, z), 0.045, RUBBER, RUBBER, 8)
    return P


# ---------------- steering carriers (mudguard turns with the wheel) ----------------
def steer_part(s, tag, lod):
    P = Part('Steer_' + tag)
    arch(P, 'fender', WF['z'], WF['y'], 0.645, 0.062, s * 0.70, s * 1.20, (40, 62, 90, 118, 142) if not lod else (40, 90, 142))
    rod(P, 'spindle', (s * 0.668, WF['y'], WF['z']), (s * 0.885, WF['y'], WF['z']), 0.062, METAL_D, METAL_D, 8)
    box(P, 'strut', s * 0.671, s * 0.718, WF['y'], 1.19, WF['z'] - 0.035, WF['z'] + 0.035, METAL_D)
    box(P, 'strut_top', s * 0.674, s * 0.752, 1.162, 1.202, WF['z'] - 0.032, WF['z'] + 0.032, METAL_D)
    return P


def wheel_part(nm, W, s, lod):
    P = Part(nm); c = (s * W['x'], W['y'], W['z'])
    wheel(P, c, W['d'], W['w'], W['lugs'], outer=s, lug_h=W['lug_h'], lod=lod)
    return P, c


# ---------------- 3-point linkage ----------------
def linkage_part(lod):
    P = Part('Linkage_Rear')
    py, pz = LINK_PIV; lx, ly, lz = LINK_PIN
    rod(P, 'cross_shaft', (-0.50, py, pz), (0.50, py, pz), 0.05, METAL_D, METAL_D, 6 if lod else 8)
    for s in (-1, 1):
        rod(P, f'boss{s}', (s * 0.38, py, pz), (s * 0.52, py, pz), 0.065, METAL, METAL_D, 6 if lod else 8)
        sweep(P, f'arm{s}', V(s * 0.46, py, pz), V(s * 0.54, ly, lz + 0.03), chamf_rect(0.08, 0.10, 0.015),
              [(0, 1, 0), (1, 1, 0)], METAL_D, METAL_D, METAL_D, ref=(1, 0, 0))
        tbox(P, f'eye{s}', *span(s * 0.505, s * 0.565), ly - 0.08, ly + 0.08, lz - 0.07, lz + 0.07, 0.02, METAL, METAL, METAL_D)
        rod(P, f'pin{s}', (s * 0.40, ly, lz), (s * 0.555, ly, lz), 0.026, METAL_D, METAL_L, 6)
        if not lod:
            box(P, f'ball_lock{s}', s * 0.563, s * 0.585, ly - 0.025, ly + 0.025, lz - 0.025, lz + 0.025, SIGNAL)
    return P


def piston(side, tag, kind, lod):
    """telescopic lift strut: cylinder hangs from the body bracket, rod rises from the arm; the script aims them"""
    s = side
    top = V(s * CYL_TOP[0], CYL_TOP[1], CYL_TOP[2]); bot = V(s * ROD_BOT[0], ROD_BOT[1], ROD_BOT[2])
    if kind == 'Cyl':
        P = Part(f'Piston_{tag}_Cyl')
        rod(P, 'barrel', top, top.lerp(bot, 0.62), 0.045, RED, METAL_D, 6 if lod else 10)
        if not lod: rod(P, 'eye_top', top - V(0.045, 0, 0), top + V(0.045, 0, 0), 0.032, METAL_D, METAL_D, 8)
        return P, tuple(top)
    P = Part(f'Piston_{tag}_Rod')
    rod(P, 'ram', bot, bot.lerp(top, 0.64), 0.025, METAL_L, METAL_L, 6 if lod else 8)
    if not lod: rod(P, 'eye_bottom', bot - V(0.04, 0, 0), bot + V(0.04, 0, 0), 0.032, METAL_D, METAL_D, 8)
    return P, tuple(bot)


def toplink_part(lod):
    P = Part('TopLink')
    a, b = Vector(TOPLINK_PIV), Vector(TOPLINK_END)
    rod(P, 'turnbuckle', a, b, 0.026, METAL_L, METAL_D, 6 if lod else 8)
    if not lod:
        rod(P, 'sleeve', a.lerp(b, 0.30), a.lerp(b, 0.68), 0.043, METAL, METAL_D, 8)
        for k, p in enumerate((a, b)):
            rod(P, f'ball{k}', p - V(0.035, 0, 0), p + V(0.035, 0, 0), 0.036, METAL_D, METAL_D, 8)
    return P


# ---------------- model ----------------
def specs(lod):
    py, pz = LINK_PIV
    out = [PartSpec(body_part(lod))]
    out.append(PartSpec(linkage_part(lod), (0, py, pz)))
    out.append(PartSpec(door_part(lod), DOOR_PIV))
    if not lod:
        out.append(PartSpec(body_glass(), (0, 0, 0), glass=True))
        out.append(PartSpec(door_glass(), DOOR_PIV, glass=True))
    out.append(PartSpec(steering_wheel(lod), STEER_HUB))
    out.append(PartSpec(beacon_part(lod), BEACON))
    out.append(PartSpec(toplink_part(lod), TOPLINK_PIV))
    for tag, s in (('L', -1), ('R', 1)):
        P, piv = piston(s, tag, 'Cyl', lod); out.append(PartSpec(P, piv))
        P, piv = piston(s, tag, 'Rod', lod); out.append(PartSpec(P, piv, parent='Linkage_Rear' if not lod else None))
    for tag, s in (('FL', -1), ('FR', 1)):
        c = (s * WF['x'], WF['y'], WF['z'])
        out.append(PartSpec(steer_part(s, tag, lod), c))
        P, c = wheel_part('Wheel_' + tag, WF, s, lod); out.append(PartSpec(P, c, parent=None if lod else 'Steer_' + tag))
    for tag, s in (('RL', -1), ('RR', 1)):
        P, c = wheel_part('Wheel_' + tag, WR, s, lod); out.append(PartSpec(P, c))
    return out


EMPTIES = [('Link3P_Rear', 'Linkage_Rear', V(0, LINK_PIN[1], LINK_PIN[2])), ('PTO_Rear', None, V(0, *PTO)),
           ('Hitch_Rear', None, V(0, *HITCH)), ('Seat', None, V(*SEAT))]

m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=11000)
print('== travel')
for tag in ('FL', 'FR'):
    travel_check(m, 'Steer_' + tag, (0, 1, 0), (-30, -15, 15, 30), ['Body'], 'steering')
travel_check(m, 'Door_L', (0, 1, 0), (10, 25, 45, 70, 85), ['Body', 'Body_Glass'], 'open')
travel_check(m, 'Linkage_Rear', (1, 0, 0), (-10, 10, 20, 28), ['Body', 'Wheel_RL', 'Wheel_RR'], 'lift')
os.makedirs(CHECK_DIR, exist_ok=True)
check_renders(m, CHECK_DIR, ID)
if MODE == 'export':
    export(m)
