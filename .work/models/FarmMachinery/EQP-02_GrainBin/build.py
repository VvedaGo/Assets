# EQP-02 GrainBin (FMS_Mach_GrainBin) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# Unchanged: wall, door hinge, roof hatch, height 6.00. New: grain behind the door, unload auger with a spinning screw
# stub, aeration fan, turbine vent, level gauge with a sliding marker, roof seams and ladder platform; LOD1.
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'EQP-02', PREFIX + 'GrainBin'
N = 24
R_WALL, R_BASE, R_EAVE = 2.90, 3.00, 3.00
Y_WALL0, Y_WALL1, Y_EAVE, Y_APEX = 0.19, 4.40, 4.43, 5.78
BANDS = (2.00, 2.80, 3.60, 4.25)
LAD_R, LAD_W = 3.15, 0.22
HATCH = (0.75, 1.46)
PH = math.radians(90 - 180 / N)                  # a facet is centred on +Z (door) and on -X (ladder)
FAN_A = math.radians(-45)                        # aeration fan, azimuth in the (x, z) plane
AUG_A = math.radians(45)                         # unload auger
GAUGE_A = math.radians(120)


def pring(y, ap, n=N, ph=PH):
    rc = ap / math.cos(math.pi / n)
    return [V(rc * math.cos(ph + 2 * math.pi * k / n), y, rc * math.sin(ph + 2 * math.pi * k / n)) for k in range(n)]


def rad(a): return V(math.cos(a), 0, math.sin(a))
def tan(a): return V(-math.sin(a), 0, math.cos(a))


def roof_y(r):
    return Y_EAVE + (R_EAVE - r) * (Y_APEX - Y_EAVE) / (R_EAVE - 0.32)


def obox(P, n, a, r0, r1, y0, y1, w, slot, offset=0.0):
    """box oriented along the radial direction at azimuth a"""
    u, t = rad(a), tan(a)
    def ring(r): return [u * r + t * (offset - w / 2) + V(0, y0, 0), u * r + t * (offset + w / 2) + V(0, y0, 0),
                         u * r + t * (offset + w / 2) + V(0, y1, 0), u * r + t * (offset - w / 2) + V(0, y1, 0)]
    P.loft(n, [ring(r0), ring(r1)], slot, slot, slot)


def body_part(lod):
    P = Part('Body')
    P.loft('base', [pring(0.0, R_BASE), pring(0.15, R_BASE), pring(0.20, R_BASE - 0.05)], METAL_D, METAL_D, METAL_D)
    P.loft('wall', [pring(Y_WALL0, R_WALL), pring(Y_WALL1, R_WALL)], METAL_L, METAL_D, METAL_L)
    for k in range(1, 12):
        a = math.radians(90 + 30 * k)
        obox(P, f'rib{k}', a, R_WALL - 0.02, R_WALL + 0.05, 0.205, Y_WALL1 - 0.07, 0.095, METAL)
    for i, yb in enumerate(BANDS):
        y0, y1 = yb - 0.07, yb + 0.07
        P.torus_loft(f'band{i}', [pring(y0, 2.93), pring(y0 + 0.03, 2.96), pring(y1 - 0.03, 2.96), pring(y1, 2.93), pring(y1, 2.87), pring(y0, 2.87)], (METAL, METAL_D)[i % 2])
    P.loft('roof', [pring(Y_EAVE - 0.08, R_EAVE - 0.04), pring(Y_EAVE - 0.04, R_EAVE), pring(Y_EAVE, R_EAVE), pring(Y_APEX, 0.32)],
           lambda j, k: METAL_D if j < 2 else METAL, METAL_D, METAL)
    P.loft('knob', [pring(Y_APEX - 0.03, 0.30, 12, math.pi / 12), pring(Y_APEX + 0.09, 0.30, 12, math.pi / 12)], METAL_D, METAL_D, METAL)
    rod(P, 'vent_spindle', (0, Y_APEX + 0.07, 0), (0, Y_APEX + 0.205, 0), 0.045, METAL_L, METAL_L, 6)
    # roof seams
    if not lod:
        for k in range(12):
            a = math.radians(15 + 30 * k)
            if abs(math.degrees(a) - 180) < 20: continue
            u = rad(a)
            rod(P, f'seam{k}', tuple(u * 2.96 + V(0, roof_y(2.96) + 0.012, 0)), tuple(u * 0.42 + V(0, roof_y(0.42) + 0.012, 0)), 0.024, METAL_L, METAL_L, 4)
    # door frame, dark inside and the grain lying behind the door
    for s in (-1, 1):
        box(P, f'jamb{s}', s * 0.452, s * 0.55, 0.205, 2.00, 2.86, 2.985, METAL_D)
    box(P, 'lintel', -0.454, 0.454, 1.898, 1.998, 2.862, 2.983, METAL_D)
    box(P, 'inside', -0.455, 0.455, 0.208, 1.902, 2.866, 2.901, TYRE)
    zloft(P, 'grain', [(2.896, [(-0.451, 0.212), (0.451, 0.212), (0.451, 0.80), (0.15, 1.05), (-0.20, 0.92), (-0.451, 1.12)]),
                       (2.904, [(-0.451, 0.212), (0.451, 0.212), (0.451, 0.80), (0.15, 1.05), (-0.20, 0.92), (-0.451, 1.12)])], GRAIN, GRAIN, GRAIN)
    for k, y in enumerate((0.42, 1.60)):
        box(P, f'hinge{k}', -0.52, -0.43, y - 0.06, y + 0.06, 2.975, 3.0, METAL_L)
    # ladder on -X with a landing at the eave
    u = V(-1, 0, 0)
    for s in (-1, 1):
        box(P, f'rail{s}', -LAD_R - 0.04, -LAD_R + 0.04, 0.0, Y_EAVE - 0.02, s * LAD_W - 0.04, s * LAD_W + 0.04, METAL_L)
        for yb in (1.00, 2.40, 3.20):
            box(P, f'bracket{s}{yb}', -LAD_R + 0.03, -(R_WALL - 0.02), yb - 0.04, yb + 0.04, s * LAD_W - 0.03, s * LAD_W + 0.03, METAL)
        a = V(-LAD_R, Y_EAVE - 0.05, s * LAD_W); b = V(-(HATCH[1] + 0.05), roof_y(HATCH[1] + 0.05) + 0.03, s * LAD_W)
        sweep(P, f'roof_rail{s}', a, b, [(0.04, 0.04), (-0.04, 0.04), (-0.04, -0.04), (0.04, -0.04)], [(0, 1, 0), (1, 1, 0)], METAL_L, METAL_L, METAL_L, ref=(0, 0, 1))
        box(P, f'roof_post{s}', -(R_EAVE - 0.02), -(R_EAVE - 0.08), roof_y(R_EAVE - 0.05) - 0.05, Y_EAVE + 0.06, s * LAD_W - 0.03, s * LAD_W + 0.03, METAL_L)
        if not lod:
            tube_path(P, f'landing_rail{s}', [(-3.12, 4.40, s * 0.47), (-3.12, 5.00, s * 0.47), (-2.55, 5.28, s * 0.47), (-2.55, roof_y(2.55), s * 0.47)], 0.022, SIGNAL)
    for i in range(8 if not lod else 5):
        y = 0.45 + (0.50 if not lod else 0.875) * i
        box(P, f'rung{i}', -LAD_R - 0.03, -LAD_R + 0.03, y - 0.03, y + 0.03, -LAD_W + 0.035, LAD_W - 0.035, METAL_L)
    box(P, 'landing', -3.17, -2.93, 4.30, 4.345, -0.50, -0.265, METAL_D)
    box(P, 'landing_r', -3.17, -2.93, 4.30, 4.345, 0.265, 0.50, METAL_D)
    r0, r1 = HATCH
    def slab(r_a, r_b, h0, h1, w):
        bot = [V(-r_a, roof_y(r_a) + h0, -w), V(-r_b, roof_y(r_b) + h0, -w), V(-r_b, roof_y(r_b) + h0, w), V(-r_a, roof_y(r_a) + h0, w)]
        return [bot, [V(p.x, p.y + (h1 - h0), p.z) for p in bot]]
    P.loft('hatch_curb', slab(r0 + 0.03, r1 - 0.03, -0.06, 0.10, 0.37), METAL_D, METAL_D, METAL_D)
    # unload auger outlet: housing at the base, rising tube and motor
    u, t = rad(AUG_A), tan(AUG_A)
    obox(P, 'aug_box', AUG_A, R_WALL - 0.06, 3.22, 0.05, 0.50, 0.46, RED)
    a, b = u * 3.16 + V(0, 0.34, 0), u * 3.95 + V(0, 0.82, 0)
    sweep(P, 'aug_tube', a, b, ngon(0.14, 8 if lod else 12, 0), [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=tuple(t))
    d = (b - a).normalized()
    sweep(P, 'aug_collar', b - d * 0.09, b + d * 0.012, ngon(0.165, 8 if lod else 12, 0), [(0, 1, 0), (1, 1, 0)], SIGNAL, METAL_D, TYRE, ref=tuple(t))
    rod(P, 'aug_leg', tuple(u * 3.74 + V(0, 0.0, 0)), tuple(u * 3.74 + V(0, 0.58, 0)), 0.032, METAL_D, METAL_D, 6)
    rod(P, 'aug_motor', tuple(u * 3.12 + t * 0.22 + V(0, 0.30, 0)), tuple(u * 3.12 + t * 0.48 + V(0, 0.30, 0)), 0.13, METAL_D, METAL, 8 if lod else 12)
    # aeration fan: housing ring on a plinth and a duct into the wall
    u, t = rad(FAN_A), tan(FAN_A)
    obox(P, 'fan_plinth', FAN_A, R_WALL + 0.08, 3.62, 0.0, 0.12, 0.90, METAL_D)
    obox(P, 'fan_duct', FAN_A, R_WALL - 0.06, 3.22, 0.30, 0.82, 0.44, METAL)
    obox(P, 'fan_back', FAN_A, 3.18, 3.26, 0.14, 1.00, 0.86, RED_D)
    for s in (-1, 1):
        obox(P, f'fan_side{s}', FAN_A, 3.252, 3.52, 0.115, 1.02, 0.07, RED, s * 0.43)
    obox(P, 'fan_top', FAN_A, 3.254, 3.518, 0.955, 1.017, 0.80, RED)
    if not lod:
        for i, y in enumerate((0.33, 0.57, 0.81)):
            obox(P, f'guard_h{i}', FAN_A, 3.535, 3.555, y - 0.009, y + 0.009, 0.90, METAL_L)
        for i, off in enumerate((-0.22, 0.0, 0.22)):
            obox(P, f'guard_v{i}', FAN_A, 3.551, 3.571, 0.13, 1.01, 0.018, METAL_L, off)
    # level gauge rail
    obox(P, 'gauge_rail', GAUGE_A, R_WALL - 0.01, R_WALL + 0.075, 0.60, 3.45, 0.10, CREAM)
    if not lod:
        for i in range(10):
            y = 0.72 + 0.29 * i
            obox(P, f'tick{i}', GAUGE_A, R_WALL + 0.070, R_WALL + 0.083, y, y + 0.025, 0.16 if i % 3 == 0 else 0.09, RUBBER)
    return P


def door_part(lod):
    P = Part('Door')
    box(P, 'panel', -0.44, 0.44, 0.222, 1.885, 2.915, 2.955, METAL)
    if lod: return P
    for k, y in enumerate((0.62, 1.05, 1.48)):
        box(P, f'brace{k}', -0.40, 0.40, y - 0.03, y + 0.03, 2.952, 2.968, METAL_L)
    ring_wheel(P, 'handwheel', (0.24, 1.26, 2.985), (0, 0, 1), 0.10, 0.012, RED, 12)
    rod(P, 'spindle', (0.24, 1.26, 2.95), (0.24, 1.26, 2.992), 0.022, RED_D, RED_D, 6)
    wire(P, 'spoke', V(0.145, 1.26, 2.985), V(0.335, 1.26, 2.985), 0.011, RED)
    return P


def hatch_part(lod):
    P = Part('Roof_Hatch')
    r0, r1 = HATCH
    bot = [V(-r0, roof_y(r0) + 0.101, -0.42), V(-r1, roof_y(r1) + 0.101, -0.42), V(-r1, roof_y(r1) + 0.101, 0.42), V(-r0, roof_y(r0) + 0.101, 0.42)]
    P.loft('lid', [bot, [V(p.x, p.y + 0.06, p.z) for p in bot]], METAL, METAL_D, METAL_L)
    if not lod:
        box(P, 'lid_grip', -(r1 - 0.12), -(r1 - 0.24), roof_y(r1 - 0.18) + 0.155, roof_y(r1 - 0.18) + 0.22, -0.10, 0.10, METAL_D)
    return P


def vent_part(lod):
    """turbine vent on the roof apex, spins about Y; top of the bin at Y 6.00"""
    P = Part('Vent_Turbine')
    y0 = Y_APEX + 0.105
    rod(P, 'base', (0, y0, 0), (0, y0 + 0.022, 0), 0.25, METAL_D, METAL, 8 if lod else 14)
    count = 6 if lod else 12
    for k in range(count):
        a = 2 * math.pi * k / count
        u, t = rad(a), tan(a)
        sweep(P, f'blade{k}', u * 0.215 + V(0, y0 + 0.015, 0), u * 0.17 + t * 0.07 + V(0, y0 + 0.085, 0), [(0.014, 0.036), (-0.014, 0.036), (-0.014, -0.036), (0.014, -0.036)],
              [(0, 1, 0), (1, 1, 0)], METAL_L, METAL_L, METAL_L, ref=tuple(u))
    P.loft('cap', [pring(y0 + 0.078, 0.235, 8 if lod else 14, 0.0), pring(y0 + 0.115, 0.19, 8 if lod else 14, 0.0), pring(6.0, 0.045, 8 if lod else 14, 0.0)], RED, METAL_D, RED_D)
    return P


def fan_part(lod):
    """fan wheel, axis radial at azimuth -45 deg"""
    P = Part('Fan_Rotor')
    u, t = rad(FAN_A), tan(FAN_A)
    c = u * 3.39 + V(0, 0.545, 0)
    rod(P, 'hub', tuple(c - u * 0.118), tuple(c + u * 0.085), 0.085, METAL_D, SIGNAL, 8 if lod else 12)
    count = 4 if lod else 7
    for k in range(count):
        a = 2 * math.pi * k / count
        d = t * math.cos(a) + V(0, math.sin(a), 0); q = -t * math.sin(a) + V(0, math.cos(a), 0)
        sweep(P, f'blade{k}', c + d * 0.06, c + d * 0.375, [(0.07, 0.008), (-0.07, 0.008), (-0.07, -0.008), (0.07, -0.008)],
              [(0, 0.7, 0), (1, 1, 0)], METAL_L, METAL, METAL_L, ref=tuple(q * 0.8 + u * 0.6))
    return P, tuple(c)


def marker_part(lod):
    """float marker of the level gauge; slides along Y (rest = low)"""
    P = Part('Level_Marker')
    obox(P, 'marker', GAUGE_A, R_WALL + 0.085, R_WALL + 0.15, 0.95, 1.07, 0.24, SIGNAL)
    c = rad(GAUGE_A) * (R_WALL + 0.11) + V(0, 1.01, 0)
    return P, tuple(c)


def screw_part(lod):
    """screw stub visible in the mouth of the unload auger"""
    P = Part('Unload_Screw')
    u = rad(AUG_A)
    a, b = u * 3.16 + V(0, 0.34, 0), u * 3.95 + V(0, 0.82, 0)
    d = (b - a).normalized()
    p0, p1 = b - d * 0.02, b + d * 0.18
    rod(P, 'shaft', p0, p1, 0.030, METAL_L, METAL_L, 6)
    helix_along(P, 'flight', p0.lerp(p1, 0.10), p0.lerp(p1, 0.82), 0.026, 0.115, 1.5, 0.016, METAL_L, CREAM, 6 if lod else 12)
    return P, tuple(p0.lerp(p1, 0.5))


def specs(lod):
    r0 = HATCH[0]
    out = [PartSpec(body_part(lod)), PartSpec(door_part(lod), (-0.45, 1.05, 2.958)),
           PartSpec(hatch_part(lod), (-r0, roof_y(r0) + 0.16, 0)), PartSpec(vent_part(lod), (0, Y_APEX + 0.105, 0))]
    for fn in (fan_part, marker_part, screw_part):
        P, piv = fn(lod); out.append(PartSpec(P, piv))
    return out


m = assemble(NAME, specs(0), specs(1), [])
report(m, budget=6000)
print('== travel')
travel_check(m, 'Door', (0, 1, 0), (-25, -60, -95), ['Body'], 'open')
travel_check(m, 'Roof_Hatch', (0, 0, 1), (-35, -70), ['Body'], 'open')
travel_check(m, 'Fan_Rotor', (math.cos(FAN_A), 0, math.sin(FAN_A)), (17, 40), ['Body'], 'spin')
run_checks(m, ID)
