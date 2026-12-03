# PRP-01 Windrow (FMS_Mach_Windrow) - deep rework 2026-12-03 (REWORK_FULL.md).
#   blender --background --factory-startup --python build.py -- quick|build|export
# 4.000 m module along Z, bbox 1.40 x 0.44; both end profiles identical (snap end to end). New: lumpier body and loose
# straw on it; LOD1.
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_full import *

ID, NAME = 'PRP-01', PREFIX + 'Windrow'
HALF = [(0.70, 0.0), (0.64, 0.10), (0.50, 0.21), (0.34, 0.32), (0.16, 0.385)]
END = HALF + [(0.0, 0.372)] + [(-x, y) for x, y in reversed(HALF)]


def profiles(lod):
    """sections along Z; the first and the last are the fixed END profile"""
    rnd = random.Random(7)
    zs = [-2.0, -1.0, 0.0, 1.0, 2.0] if lod else [-2.0 + 0.5 * i for i in range(9)]
    out = []
    for i, z in enumerate(zs):
        if i in (0, len(zs) - 1):
            out.append((z, END)); continue
        lump = rnd.uniform(-0.045, 0.04); drift = rnd.uniform(-0.045, 0.045)
        prof = []
        for k, (x, y) in enumerate(END):
            if k in (0, len(END) - 1): prof.append((x * (1.0 - rnd.uniform(0.0, 0.07)), 0.0))
            else:
                w = 1.0 - abs(x) / 0.75
                prof.append((x * (1.0 - rnd.uniform(-0.01, 0.06)) + drift * w, max(0.05, min(0.405, y + lump * (0.35 + w) + rnd.uniform(-0.018, 0.018)))))
        out.append((z, prof))
    return out


def surface(secs, z, x):
    """height of the body at (x, z)"""
    for (z0, p0), (z1, p1) in zip(secs, secs[1:]):
        if z0 <= z <= z1:
            f = (z - z0) / (z1 - z0)
            def h(p):
                for (xa, ya), (xb, yb) in zip(p, p[1:]):
                    if xb <= x <= xa and xa != xb: return ya + (yb - ya) * (x - xa) / (xb - xa)
                return 0.05
            return h(p0) * (1 - f) + h(p1) * f
    return 0.1


def windrow_part(lod):
    P = Part('Windrow')
    secs = profiles(lod)
    rings = [[V(x, y, z) for x, y in prof] for z, prof in secs]
    P.loft('windrow', rings, GRAIN, GRAIN, GRAIN)
    rnd = random.Random(23)
    count = 28 if lod else 130
    for i in range(count):
        for _ in range(40):
            z = rnd.uniform(-1.72, 1.72); x = rnd.uniform(-0.55, 0.55)
            yaw = rnd.gauss(0.0, 0.55); length = rnd.uniform(0.30, 0.52)
            dx, dz = math.sin(yaw) * length / 2, math.cos(yaw) * length / 2
            if abs(x) + abs(dx) < 0.66: break
        a = V(x - dx, 0, z - dz); b = V(x + dx, 0, z + dz)
        lift = rnd.uniform(0.006, 0.030)
        a.y = min(0.418, surface(secs, a.z, a.x) + 0.004); b.y = min(0.428, surface(secs, b.z, b.x) + lift)
        wire(P, f'straw{i}', a, b, rnd.uniform(0.008, 0.012) * (1.8 if lod else 1.0), (GRAIN, GRAIN, CREAM_D, GRAIN)[i % 4])
    return P


m = assemble(NAME, [PartSpec(windrow_part(0))], [PartSpec(windrow_part(1))], [])
report(m, budget=1600)
ob = m['obs']['Windrow']
zs = [-(ob.matrix_world @ v.co).y for v in ob.data.vertices]
print(f'  swept: module length {max(zs) - min(zs):.4f} m, end profiles shared: {len(END)} vertices each')
run_checks(m, ID)
