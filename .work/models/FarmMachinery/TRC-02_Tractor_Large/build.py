# TRC-02 Tractor_Large - articulated four-wheel tractor on dual wheels, rebuilt 2026-12-03 (REWORK_LITE.md): its own
# silhouette class (long front frame, cab behind the joint, eight tyres). Cab and rear linkage come from _common/fm_tractor.
# blender --background --factory-startup --python build.py -- build|export
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *
from fm_tractor import *
import fm_tractor as T

ID, NAME = 'TRC-02', PREFIX + 'Tractor_Large'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'

CAB = Vector((0.0, 0.40, -0.20))                  # cab modules of fm_tractor moved up and back
REAR = Vector((0.0, 0.0, -0.75))                  # rear end (linkage, PTO, drawbar fork) moved back
JOINT = (0.0, 1.00, 0.35)                         # articulation, axis Y
WHEEL_D, WHEEL_Y, FRONT_Z_AX, REAR_Z_AX = 1.90, 0.954, 1.35, -1.70
TYRE_IN, TYRE_OUT = (0.95, 0.42), (1.42, 0.40)    # |x| centre, width of the two tyres of a dual wheel
F_PIV, F_PIN = (0.60, 2.40), (0.45, 0.60, 2.87)   # front linkage pivot (y, z); pins -> Link3P_Front
STEER_A, STEER_B = (0.545, 1.17, -0.10), (0.545, 1.17, 0.76)      # |x|: steering ram on rear / front frame


def move(P, off):
    for v in P.bm.verts: v.co += off
    return P


def absorb(P, T_):
    """append the components of part T_ to P"""
    layer = P.slot
    for nm, faces, ground in T_.comp:
        vmap, out = {}, []
        for f in faces:
            vs = []
            for v in f.verts:
                if v not in vmap: vmap[v] = P.bm.verts.new(v.co)
                vs.append(vmap[v])
            out.append(P.face(vs, f[T_.slot]))
        P.comp.append((nm, out, ground))
    T_.bm.free()


def cab_modules(lod):
    C = Part('tmp')
    cab_shell(C, lod); interior(C, lod); mirrors(C, lod); grab_rails(C, lod); beacon_base(C)
    return move(C, CAB)


def rear_frame(lod):
    P = Part('Body')
    box(P, 'chassis', -0.36, 0.36, 0.72, 1.28, -2.42, 0.12, RUBBER)
    box(P, 'cab_under', -0.50, 0.50, 1.22, 1.70, -1.38, 0.04, RUBBER)
    box(P, 'rear_housing', -0.46, 0.46, 0.55, 1.34, -2.546, -1.98, RUBBER)
    for s in (-1, 1):
        rod(P, f'rear_axle{s}', (s * 0.34, WHEEL_Y, REAR_Z_AX), (s * 0.76, WHEEL_Y, REAR_Z_AX), 0.15, RUBBER, METAL_D, 6 if lod else 10)
    for k, y in enumerate((0.72, 1.188)):                      # joint tongues of the rear frame
        box(P, f'tongue{k}', -0.26, 0.26, y, y + 0.08, 0.05, 0.43, METAL)
    rod(P, 'joint_pin', (0, 0.68, JOINT[2]), (0, 1.32, JOINT[2]), 0.075, METAL_L, METAL_D, 8 if lod else 12)
    absorb(P, cab_modules(lod))
    for s in (-1, 1):
        # rear mudguards over the dual wheels, joined to the cab, lamps
        arch(P, f'fender{s}', REAR_Z_AX, WHEEL_Y, 1.07, 0.085, s * 0.57, s * 1.66, (30, 55, 85, 115, 152) if not lod else (30, 90, 152))
        box(P, f'fender_join{s}', s * 0.50, s * 0.60, 1.62, 2.22, -1.36, -0.82, RED_D)
        box(P, f'steer_foot{s}', s * 0.34, s * (STEER_A[0] + 0.05), 1.13, 1.215, STEER_A[2] - 0.045, STEER_A[2] + 0.045, METAL_D)
        # ladder: stringers hung from the cab underframe, four treads
        for z in (-0.56, -0.22):
            box(P, f'stringer{s}_{z}', s * 0.64, s * 0.69, 0.497, 1.66, z - 0.016, z + 0.016, METAL_D)
            box(P, f'hanger{s}_{z}', s * 0.47, s * 0.66, 1.52, 1.58, z - 0.013, z + 0.013, METAL_D)
        for i, (y, xo) in enumerate(((0.50, 0.97), (0.80, 0.91), (1.10, 0.85), (1.40, 0.79))):
            box(P, f'tread{s}_{i}', s * 0.58, s * xo, y, y + 0.05, -0.575, -0.205, RUBBER, METAL_D)
        if not lod:
            box(P, f'tail_house{s}', s * 1.02, s * 1.42, 1.44, 1.60, -2.72, -2.63, RUBBER)
            box(P, f'tail_stop{s}', s * 1.26, s * 1.39, 1.465, 1.575, -2.745, -2.715, RED)
            box(P, f'tail_turn{s}', s * 1.08, s * 1.21, 1.465, 1.575, -2.743, -2.715, SIGNAL)
            box(P, f'tail_stay{s}', s * 1.14, s * 1.24, 1.50, 1.62, -2.665, -2.56, METAL_D)
            box(P, f'flap{s}', s * 0.80, s * 1.60, 1.00, 1.52, -0.815, -0.775, RUBBER)
    R = Part('tmp'); rear_end(R, lod); absorb(P, move(R, REAR))
    return P


def front_frame(lod):
    P = Part('Frame_Front')
    box(P, 'chassis', -0.40, 0.40, 0.74, 1.30, 0.665, 2.34, RUBBER)
    box(P, 'tongue', -0.22, 0.22, 0.83, 1.16, 0.18, 0.72, METAL_D)
    box(P, 'front_axle', -0.76, 0.76, WHEEL_Y - 0.13, WHEEL_Y + 0.13, FRONT_Z_AX - 0.14, FRONT_Z_AX + 0.14, RUBBER)
    tbox(P, 'hood', -0.56, 0.56, 1.28, 2.30, 0.48, 2.32, 0.13, RED, RED_D, RED_D, RED)
    box(P, 'grille', -0.46, 0.46, 1.36, 2.04, 2.31, 2.352, TYRE)
    box(P, 'bumper', -0.52, 0.52, 0.76, 1.04, 2.32, 2.47, METAL_D)
    for s in (-1, 1):
        box(P, f'stripe{s}', s * 0.552, s * 0.572, 2.04, 2.11, 0.56, 2.24, CREAM)
        box(P, f'vent{s}', s * 0.552, s * 0.570, 1.46, 1.92, 0.72, 1.62, RUBBER)
        arch(P, f'fender{s}', FRONT_Z_AX, WHEEL_Y, 1.07, 0.075, s * 0.62, s * 1.66, (35, 60, 90, 118, 140) if not lod else (35, 90, 140))
        box(P, f'fender_stay{s}', s * 0.54, s * 0.66, 1.94, 2.03, 1.24, 1.46, METAL_D)
        box(P, f'tank{s}', s * 0.39, s * 0.64, 0.58, 1.12, 0.50, 0.74, RED_D)
        box(P, f'steer_lug{s}', s * 0.38, s * (STEER_B[0] + 0.045), 1.14, 1.20, STEER_B[2] - 0.04, STEER_B[2] + 0.04, METAL_D)
        box(P, f'link_plate{s}', s * 0.36, s * 0.48, 0.50, 0.80, 2.30, 2.45, METAL_D)
        for k, y in enumerate((2.12, 1.42)):
            if lod:
                box(P, f'lamp{s}_{k}', s * 0.27, s * 0.43, y - 0.05, y + 0.05, 2.30, 2.362, LAMP)
            elif k == 0:
                rod(P, f'lamp_rim{s}_{k}', (s * 0.31, y, 2.31), (s * 0.31, y, 2.372), 0.074, METAL_L, METAL_L, 10)
                rod(P, f'lamp{s}_{k}', (s * 0.31, y, 2.36), (s * 0.31, y, 2.39), 0.052, LAMP, LAMP, 10)
    # exhaust stack and pre-cleaner on the rear of the hood
    rod(P, 'muffler', (-0.34, 2.24, 0.72), (-0.34, 2.82, 0.72), 0.10, METAL_D, METAL, 8 if lod else 12)
    rod(P, 'pipe', (-0.34, 2.80, 0.72), (-0.34, 3.18, 0.72), 0.058, METAL, METAL_D, 6 if lod else 8)
    rod(P, 'pipe_tip', (-0.34, 3.15, 0.715), (-0.34, 3.27, 0.83), 0.06, METAL, RUBBER, 6 if lod else 8)
    rod(P, 'cleaner_stem', (0.34, 2.26, 0.74), (0.34, 2.52, 0.74), 0.055, RUBBER, RUBBER, 6 if lod else 8)
    rod(P, 'cleaner', (0.34, 2.46, 0.74), (0.34, 2.64, 0.74), 0.125, METAL_D, METAL, 8 if lod else 12)
    if lod: return P
    box(P, 'engine', -0.46, 0.46, 1.02, 1.29, 0.82, 1.18, METAL_D)
    box(P, 'engine_front', -0.46, 0.46, 1.02, 1.29, 1.54, 2.26, METAL_D)
    for i, z in enumerate((1.66, 1.88, 2.10)):
        box(P, f'engine_rib{i}', -0.485, 0.485, 1.06, 1.25, z - 0.04, z + 0.04, METAL)
    for i in range(9):
        x = -0.40 + 0.10 * i
        box(P, f'grille_bar{i}', x - 0.018, x + 0.018, 1.40, 2.00, 2.345, 2.378, METAL_D)
    box(P, 'grille_rim', -0.48, 0.48, 2.035, 2.085, 2.316, 2.386, METAL_L)
    for s in (-1, 1):
        for k in range(6):
            z = 0.80 + 0.14 * k
            box(P, f'slat{s}_{k}', s * 0.565, s * 0.585, 1.50, 1.88, z - 0.022, z + 0.022, METAL_D)
        box(P, f'latch{s}', s * 0.555, s * 0.585, 1.94, 2.02, 1.96, 2.08, METAL_L)
        rod(P, f'tank_cap{s}', (s * 0.53, 1.10, 0.62), (s * 0.53, 1.17, 0.62), 0.05, METAL_L, METAL, 8)
        box(P, f'marker{s}', s * 0.50, s * 0.56, 0.86, 0.96, 2.462, 2.482, SIGNAL)
    for k in range(3):
        rod(P, f'heat{k}', (-0.34, 2.34 + 0.16 * k, 0.72), (-0.34, 2.372 + 0.16 * k, 0.72), 0.118, METAL_L, METAL_L, 12)
    box(P, 'hood_seam', -0.05, 0.05, 2.29, 2.315, 0.96, 2.28, RED_D)
    rod(P, 'filler', (0.22, 2.25, 1.90), (0.22, 2.34, 1.90), 0.075, METAL_L, METAL, 10)
    rod(P, 'tow_pin', (-0.30, 0.90, 2.52), (0.30, 0.90, 2.52), 0.024, METAL_L, METAL_D, 6)
    for s in (-1, 1):
        box(P, f'tow_ear{s}', s * 0.22, s * 0.28, 0.86, 0.94, 2.45, 2.55, METAL_D)
    return P


def front_linkage(lod):
    P = Part('Linkage_Front')
    py, pz = F_PIV; lx, ly, lz = F_PIN
    rod(P, 'cross_shaft', (-0.50, py, pz), (0.50, py, pz), 0.05, METAL_D, METAL_D, 6 if lod else 8)
    for s in (-1, 1):
        sweep(P, f'arm{s}', V(s * 0.50, py, pz), V(s * 0.54, ly, lz - 0.03), chamf_rect(0.08, 0.10, 0.015),
              [(0, 1, 0), (1, 1, 0)], METAL_D, METAL_D, METAL_D, ref=(1, 0, 0))
        tbox(P, f'eye{s}', *span(s * 0.505, s * 0.565), ly - 0.08, ly + 0.08, lz - 0.07, lz + 0.07, 0.02, METAL, METAL, METAL_D)
        rod(P, f'pin{s}', (s * 0.40, ly, lz), (s * 0.555, ly, lz), 0.026, METAL_D, METAL_L, 6)
    return P


def dual_wheel(name, s, z, lod):
    P = Part(name)
    c = (s * TYRE_OUT[0], WHEEL_Y, z)
    wheel(P, c, WHEEL_D, TYRE_OUT[1], 15, outer=s, lug_h=0.11, lod=lod)
    wheel(P, (s * TYRE_IN[0], WHEEL_Y, z), WHEEL_D, TYRE_IN[1], 15, outer=s, lug_h=0.11, lod=1)
    rod(P, 'spacer', (s * (TYRE_IN[0] + 0.08), WHEEL_Y, z), (s * (TYRE_OUT[0] - 0.05), WHEEL_Y, z), 0.24, METAL_D, METAL_D, 8 if lod else 12)
    return P, c


def steer_ram(s, tag, kind, lod):
    a = V(s * STEER_A[0], STEER_A[1], STEER_A[2]); b = V(s * STEER_B[0], STEER_B[1], STEER_B[2])
    if kind == 'Cyl':
        P = Part(f'Steer_{tag}_Cyl')
        rod(P, 'barrel', a, a.lerp(b, 0.62), 0.048, RED, METAL_D, 6 if lod else 10)
        if not lod: rod(P, 'eye', a - V(0, 0.05, 0), a + V(0, 0.05, 0), 0.038, METAL_D, METAL_D, 8)
        return P, tuple(a)
    P = Part(f'Steer_{tag}_Rod')
    rod(P, 'ram', b, b.lerp(a, 0.66), 0.027, METAL_L, METAL_L, 6 if lod else 8)
    if not lod: rod(P, 'eye', b - V(0, 0.045, 0), b + V(0, 0.045, 0), 0.038, METAL_D, METAL_D, 8)
    return P, tuple(b)


def moved(P, piv, off):
    return move(P, off), tuple(V(*piv) + off)


def specs(lod):
    out = [PartSpec(rear_frame(lod)), PartSpec(front_frame(lod), JOINT)]
    out.append(PartSpec(front_linkage(lod), (0, F_PIV[0], F_PIV[1]), None if lod else 'Frame_Front'))
    P, piv = moved(linkage_part(lod), (0, LINK_PIV[0], LINK_PIV[1]), REAR); out.append(PartSpec(P, piv))
    P, piv = moved(door_part(lod), DOOR_PIV, CAB); out.append(PartSpec(P, piv))
    if not lod:
        out.append(PartSpec(move(body_glass(), CAB), (0, 0, 0), glass=True))
        P, piv = moved(door_glass(), DOOR_PIV, CAB); out.append(PartSpec(P, piv, glass=True))
    P, piv = moved(steering_wheel(lod), STEER_HUB, CAB); out.append(PartSpec(P, piv))
    P, piv = moved(beacon_part(lod), BEACON, CAB); out.append(PartSpec(P, piv))
    P, piv = moved(toplink_part(lod), TOPLINK_PIV, REAR); out.append(PartSpec(P, piv))
    for tag, s in (('L', -1), ('R', 1)):
        P, piv = piston(s, tag, 'Cyl', lod); P, piv = moved(P, piv, REAR); out.append(PartSpec(P, piv))
        P, piv = piston(s, tag, 'Rod', lod); P, piv = moved(P, piv, REAR); out.append(PartSpec(P, piv, None if lod else 'Linkage_Rear'))
        P, piv = steer_ram(s, tag, 'Cyl', lod); out.append(PartSpec(P, piv))
        P, piv = steer_ram(s, tag, 'Rod', lod); out.append(PartSpec(P, piv, None if lod else 'Frame_Front'))
    for tag, s, z, parent in (('FL', -1, FRONT_Z_AX, 'Frame_Front'), ('FR', 1, FRONT_Z_AX, 'Frame_Front'), ('RL', -1, REAR_Z_AX, None), ('RR', 1, REAR_Z_AX, None)):
        P, c = dual_wheel('Wheel_' + tag, s, z, lod); out.append(PartSpec(P, c, None if lod else parent))
    return out


EMPTIES = [('Link3P_Rear', 'Linkage_Rear', V(0, LINK_PIN[1], LINK_PIN[2]) + REAR), ('PTO_Rear', None, V(0, *PTO) + REAR),
           ('Hitch_Rear', None, V(0, *HITCH) + REAR), ('Link3P_Front', 'Linkage_Front', V(0, F_PIN[1], F_PIN[2])),
           ('Seat', None, V(*SEAT) + CAB)]
m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=16000)
print('== travel')
travel_check(m, 'Frame_Front', (0, 1, 0), (-28, -14, 14, 28), ['Body', 'Door_L', 'Wheel_RL', 'Wheel_RR'], 'articulate')
cab_door = ['Body', 'Body_Glass']
travel_check(m, 'Door_L', (0, 1, 0), (25, 45, 70), cab_door, 'open')
travel_check(m, 'Linkage_Rear', (1, 0, 0), (10, 24), ['Body', 'Wheel_RL', 'Wheel_RR'], 'lift')
travel_check(m, 'Linkage_Front', (1, 0, 0), (-12, -24), ['Frame_Front', 'Wheel_FL', 'Wheel_FR'], 'lift')
check_renders(m, os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID), ID)
if MODE == 'export':
    export(m)
