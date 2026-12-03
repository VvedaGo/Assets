# fm_full.py - helpers shared by the reworked Full models (2026-12-03, REWORK_FULL.md). Kept apart from fm_common.py,
# which belongs to the Lite rework: this file only adds, it never changes fm_common.
from fm_common import *


def zloft(P, n, sections, side, cap0, cap1):
    """loft of XY polygons along Z: sections = [(z, [(x, y)])]"""
    P.loft(n, [[V(x, y, z) for x, y in poly] for z, poly in sections], side, cap0, cap1)


def yring(y, hx, z0, z1, cx=0.0):
    return [V(cx - hx, y, z0), V(cx + hx, y, z0), V(cx + hx, y, z1), V(cx - hx, y, z1)]


def xz_pt(axis_y, axis_z, r, t, x):
    """point at angle t on a circle of radius r around an axis parallel to X"""
    return V(x, axis_y + r * math.sin(t), axis_z + r * math.cos(t))


def helix_x(P, n, ay, az, x0, x1, r_in, r_out, turns, thick, slot, edge, seg=12, phase=0.0, hand=1):
    """auger flight around an axis parallel to X: a closed band from x0 to x1 making `turns` turns"""
    steps = max(4, int(abs(turns) * seg)); rings = []
    for i in range(steps + 1):
        f = i / steps; x = x0 + (x1 - x0) * f; t = phase + hand * 2 * math.pi * turns * f
        rings.append([xz_pt(ay, az, r_in, t, x), xz_pt(ay, az, r_out, t, x),
                      xz_pt(ay, az, r_out, t, x + thick), xz_pt(ay, az, r_in, t, x + thick)])
    P.loft(n, rings, lambda j, k: edge if k == 1 else slot, slot, slot)


def helix_along(P, n, p0, p1, r_in, r_out, turns, thick, slot, edge, seg=12):
    """auger flight around any axis p0 -> p1"""
    p0, p1 = Vector(p0), Vector(p1); a = (p1 - p0).normalized()
    e1 = Vector((1, 0, 0)) if abs(a.x) < 0.9 else Vector((0, 1, 0)); e1 = (e1 - a * e1.dot(a)).normalized(); e2 = a.cross(e1)
    steps = max(4, int(abs(turns) * seg)); rings = []
    for i in range(steps + 1):
        f = i / steps; c = p0.lerp(p1, f); t = 2 * math.pi * turns * f
        u = e1 * math.cos(t) + e2 * math.sin(t)
        rings.append([c + u * r_in, c + u * r_out, c + u * r_out + a * thick, c + u * r_in + a * thick])
    P.loft(n, rings, lambda j, k: edge if k == 1 else slot, slot, slot)


def wire(P, n, p0, p1, r, slot):
    """thin 3-sided prism (8 tris): tines, straps, spokes"""
    a = Vector(p1) - Vector(p0)
    ref = (1, 0, 0) if abs(a.normalized().x) < 0.9 else (0, 1, 0)
    sweep(P, n, Vector(p0), Vector(p1), ngon(r, 3, 0), [(0, 1, 0), (1, 0.8, 0)], slot, slot, slot, ref=ref)


def ram(side_x, tag, kind, a, b, lod, barrel=RED, r=0.04):
    """telescopic ram between a (cylinder pivot) and b (rod pivot); the pose script aims both halves.
    Returns (Part, pivot). Part name Piston_<tag>_Cyl / _Rod."""
    a, b = Vector(a), Vector(b)
    if kind == 'Cyl':
        P = Part(f'Piston_{tag}_Cyl')
        rod(P, 'barrel', a, a.lerp(b, 0.62), r, barrel, METAL_D, 6 if lod else 10)
        if not lod: rod(P, 'eye_top', a - V(r * 1.15, 0, 0), a + V(r * 1.15, 0, 0), r * 0.7, METAL_D, METAL_D, 8)
        return P, tuple(a)
    P = Part(f'Piston_{tag}_Rod')
    rod(P, 'ram', b, b.lerp(a, 0.64), r * 0.57, METAL_L, METAL_L, 6 if lod else 8)
    if not lod: rod(P, 'eye_bottom', b - V(r * 1.1, 0, 0), b + V(r * 1.1, 0, 0), r * 0.7, METAL_D, METAL_D, 8)
    return P, tuple(b)


def add_rams(out, pairs, lod, barrel=RED):
    """pairs: [(tag, cylinder pivot, rod pivot, cylinder parent, rod parent, radius)]"""
    for tag, a, b, pa, pb, r in pairs:
        P, piv = ram(0, tag, 'Cyl', a, b, lod, barrel, r); out.append(PartSpec(P, piv, parent=None if lod else pa))
        P, piv = ram(0, tag, 'Rod', a, b, lod, barrel, r); out.append(PartSpec(P, piv, parent=None if lod else pb))


def run_checks(m, ID):
    """standard tail of a build script: check renders and, in export mode, the FBX"""
    mode = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
    folder = os.environ.get('PACK_CHECK') or os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID)
    os.makedirs(folder, exist_ok=True)
    if mode != 'quick': check_renders(m, folder, ID)
    if mode == 'export': export(m)


# ---------------- trailer hardware (shared contract of the pack) ----------------
def drawbar_eye(P, n, cx, cy, cz, slot=METAL_D):
    """shared drawbar ring eye: octagonal outer 0.24, hole 0.08, 0.08 thick, vertical hole axis, centred (cx, cy, cz)"""
    def ring(r, y): return [V(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), y, cz + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    P.torus_loft(n, [ring(0.12, cy - 0.04), ring(0.12, cy + 0.04), ring(0.04, cy + 0.04), ring(0.04, cy - 0.04)], slot)


def jack(P, x, y_top, z, lod, tag='jack'):
    """parking stand with foot plate (touches Y 0) and crank handle"""
    rod(P, f'{tag}_leg', (x, 0.045, z), (x, y_top * 0.62, z), 0.032, METAL_L, METAL_L, 6 if lod else 8)
    rod(P, f'{tag}_tube', (x, y_top * 0.55, z), (x, y_top + 0.03, z), 0.048, METAL, METAL_D, 6 if lod else 8)
    box(P, f'{tag}_foot', x - 0.09, x + 0.09, 0.0, 0.05, z - 0.09, z + 0.09, METAL_D)
    if not lod:
        tube_path(P, f'{tag}_crank', [(x, y_top + 0.02, z), (x, y_top + 0.075, z), (x + 0.11, y_top + 0.075, z), (x + 0.11, y_top + 0.12, z)], 0.012, METAL_L)


def tail_lamps(P, x, y, z, lod, back=True):
    """pair of rear lamp clusters facing -Z at +-x"""
    for s in (-1, 1):
        box(P, f'lamp_box{s}_{y}', s * (x - 0.13), s * (x + 0.13), y - 0.075, y + 0.075, z, z + 0.05, RUBBER)
        if lod: continue
        box(P, f'lamp_stop{s}_{y}', s * (x + 0.005), s * (x + 0.115), y - 0.055, y + 0.055, z - 0.014, z + 0.004, RED)
        box(P, f'lamp_turn{s}_{y}', s * (x - 0.115), s * (x - 0.005), y - 0.055, y + 0.055, z - 0.013, z + 0.004, SIGNAL)
