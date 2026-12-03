# ATT-05 Header_Pickup (FMS_Mach_Header_Pickup) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Header contract (unchanged): Feeder_Rear (0, 0.80, -0.9005), interface 1.60 x 0.90; bbox 3.30 x 1.15 x 1.80, Y 0.15 up.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'ATT-05', PREFIX + 'Header_Pickup'
FEEDER_REAR = (0.80, -0.9005)
OFF = -3.1005                                    # design Z of the first version -> centred Z


def Z(z): return z + OFF


DRUM = (0.62, Z(3.40))                           # pickup axis X (y, z)
AUGER = (0.585, Z(2.745))
GUARD = (1.165, Z(2.985))                        # wind guard hinge (y, z)
TINE_R = 0.40


def cr(cx, cy, w, h, c):
    return [(cx + x, cy + y) for x, y in chamf_rect(w, h, c)]


def frame_part(lod):
    P = Part('Frame')
    fy, fz = FEEDER_REAR
    box(P, 'floor', -1.55, 1.55, 0.15, 0.25, Z(2.35), Z(2.99), RED_D)
    box(P, 'back', -1.55, 1.55, 0.24, 1.22, Z(2.30), Z(2.43), RED_D)
    for s in (-1, 1):
        side = [(Z(z), y) for z, y in ((2.30, 0.15), (3.85, 0.15), (4.00, 0.32), (4.00, 0.72), (3.55, 1.12), (2.30, 1.30))]
        xprism(P, f'side{s}', s * 1.50, s * 1.65, side, RED, RED)
        box(P, f'shoe{s}', s * 1.36, s * 1.505, 0.15, 0.19, Z(3.30), Z(3.852), METAL_D)
        box(P, f'bearing{s}', s * 1.46, s * 1.505, DRUM[0] - 0.10, DRUM[0] + 0.10, DRUM[1] - 0.10, DRUM[1] + 0.10, METAL_D)
    tbox(P, 'top_beam', -1.55, 1.55, 1.04, 1.26, Z(2.40), Z(2.95), 0.04, RED, RED_D, RED_D)
    box(P, 'skid_bar', -1.51, 1.51, 0.152, 0.196, Z(3.80), Z(3.86), METAL_D)
    # rear adapter: interface frame 1.60 x 0.90 and the dark throat
    outer, inner = cr(0, fy, 1.60, 0.90, 0.06), cr(0, fy, 1.40, 0.70, 0.02)
    z0, z1 = Z(2.20) + 0.001, Z(2.305)
    P.torus_loft('adapter', [[V(x, y, z0) for x, y in outer], [V(x, y, z1) for x, y in outer], [V(x, y, z1) for x, y in inner], [V(x, y, z0) for x, y in inner]],
                 lambda j, k: (RED, RED_D, METAL_D, RED_D)[j])
    zloft(P, 'throat', [(Z(2.255), cr(0, fy, 1.42, 0.72, 0.02)), (Z(2.298), cr(0, fy, 1.42, 0.72, 0.02))], TYRE, TYRE, TYRE)
    if lod: return P
    for s in (-1, 1):
        for i, x in enumerate((0.95, 1.38)):
            box(P, f'rib{s}_{i}', s * (x - 0.04), s * (x + 0.04), 0.20, 1.18, Z(2.262), Z(2.31), RED)
        tube_path(P, f'hose{s}', [(s * 0.78, 1.13, Z(2.29)), (s * 1.02, 1.245, Z(2.285)), (s * 1.30, 1.21, Z(2.27))], 0.015, RUBBER)
    box(P, 'name_plate', -0.28, 0.28, 1.255, 1.29, Z(2.55), Z(2.80), CREAM)
    for i in range(9):
        x = -1.28 + 0.32 * i
        box(P, f'skid_bolt{i}', x - 0.02, x + 0.02, 0.19, 0.207, Z(3.81), Z(3.85), METAL_L)
    return P


def pickup_part(lod):
    """drum with rows of bent spring tines"""
    P = Part('Pickup')
    cy, cz = DRUM
    rod(P, 'drum', (-1.485, cy, cz), (1.485, cy, cz), 0.215, METAL, METAL_D, 8 if lod else 12)
    rows, per = (5, 7) if lod else (6, 12)
    for r in range(rows):
        t = 2 * math.pi * r / rows + 0.25
        rod(P, f'bar{r}', xz_pt(cy, cz, 0.232, t, -1.42), xz_pt(cy, cz, 0.232, t, 1.42), 0.024, METAL_D, METAL_D, 4 if lod else 6)
        for i in range(per):
            x = -1.32 + 2.64 * i / (per - 1) + (0.05 if r % 2 else -0.05)
            a, b, c = xz_pt(cy, cz, 0.22, t, x), xz_pt(cy, cz, 0.325, t + 0.04, x), xz_pt(cy, cz, TINE_R - 0.008, t + 0.36, x)
            if lod:
                wire(P, f'tine{r}_{i}', a, c, 0.020, SIGNAL)
            else:
                wire(P, f'tine{r}_{i}a', a, b, 0.015, SIGNAL)
                wire(P, f'tine{r}_{i}b', b - (c - b).normalized() * 0.008, c, 0.0135, SIGNAL)
    return P


def auger_part(lod):
    P = Part('Auger_Cross')
    ay, az = AUGER
    rod(P, 'tube', (-1.48, ay, az), (1.48, ay, az), 0.095, METAL_D, METAL_D, 6 if lod else 10)
    seg = 6 if lod else 11
    helix_x(P, 'flight_l', ay, az, -1.44, -0.30, 0.088, 0.222, 2.5, 0.026, METAL_L, CREAM, seg, 0.0, 1)
    helix_x(P, 'flight_r', ay, az, 1.41, 0.27, 0.088, 0.222, 2.5, 0.026, METAL_L, CREAM, seg, 0.0, 1)
    for i in range(4):
        a = math.pi / 2 * i + 0.3
        P2 = [xz_pt(ay, az, r, a, 0) for r in (0.085, 0.215)]
        box_x = 0.24 - 0.003 * i
        wire(P, f'paddle{i}a', V(-box_x * 0.6, P2[0].y, P2[0].z), V(-box_x * 0.6, P2[1].y, P2[1].z), 0.024, SIGNAL)
        wire(P, f'paddle{i}b', V(box_x * 0.6, P2[0].y, P2[0].z), V(box_x * 0.6, P2[1].y, P2[1].z), 0.024, SIGNAL)
    return P


def guard_part(lod):
    """wind guard in front of the drum: two arms, a bar and hanging fingers; lifts about X"""
    P = Part('Guard')
    hy, hz = GUARD
    by, bz = 1.075, Z(3.80)
    rod(P, 'hinge', (-1.47, hy, hz), (1.47, hy, hz), 0.030, METAL_D, METAL_D, 6 if lod else 8)
    for s in (-1, 1):
        sweep(P, f'arm{s}', V(s * 1.43, hy, hz), V(s * 1.43, by, bz), chamf_rect(0.050, 0.065, 0.010), [(0, 1, 0), (1, 1, 0)], RED, RED_D, RED_D, ref=(1, 0, 0))
    rod(P, 'bar', (-1.463, by, bz), (1.463, by, bz), 0.045, RED, RED_D, 6 if lod else 8)
    count = 7 if lod else 15
    for i in range(count):
        x = -1.32 + 2.64 * i / (count - 1)
        wire(P, f'finger{i}', V(x, by - 0.01, bz + 0.015), V(x, 0.905, bz + 0.12), 0.017, METAL_L)
    return P


def specs(lod):
    return [PartSpec(frame_part(lod)), PartSpec(pickup_part(lod), (0, DRUM[0], DRUM[1])),
            PartSpec(auger_part(lod), (0, AUGER[0], AUGER[1])), PartSpec(guard_part(lod), (0, GUARD[0], GUARD[1]))]


m = assemble(NAME, specs(0), specs(1), [('Feeder_Rear', None, V(0, FEEDER_REAR[0], FEEDER_REAR[1]))])
report(m, budget=3000)
print('== travel')
travel_check(m, 'Guard', (1, 0, 0), (-35, -18, 3), ['Frame', 'Pickup', 'Auger_Cross'], 'wind guard')
print(f'  drum/auger swept clearance {math.hypot(DRUM[0] - AUGER[0], DRUM[1] - AUGER[1]) - TINE_R - 0.224:.3f} m')
run_checks(m, ID)
