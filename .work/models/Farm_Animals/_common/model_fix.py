# model_fix.py - corrections from the all-round model review (2026-12-04), applied to the joined skinned mesh right
# after the parts are merged (animal_finish._join):
#   bridges  low-poly fillers between parts that showed a gap (neck of lamb / kid / pig / kitten / sheep, butterfly waist,
#            duck and goose tail layers); the rings are weighted from bone to bone so they follow every clip
#   rooster  the sickle feathers are fanned out and thickened (from front and back the tail read as one flat blade)
# Armature space: front = -Y, up = +Z, metres.
import math
import bmesh
from mathutils import Vector

# species -> list of (colour group, sides, [(centre, radius, {bone: weight})])
BRIDGES = {
    'Lamb': [
        ('Wool_Neck|Neck1', 7, [((0, -0.050, 0.440), 0.100, {'Spine2': 1}), ((0, -0.085, 0.515), 0.118, {'Neck1': 1}),
                                ((0, -0.100, 0.590), 0.108, {'Neck2': 1}), ((0, -0.100, 0.650), 0.080, {'Head': 1})]),
        ('Wool_Neck|Neck1', 5, [((0.080, -0.040, 0.490), 0.040, {'Neck1': 1}), ((0.095, -0.055, 0.540), 0.068, {'Neck1': 1}),
                                ((0.070, -0.070, 0.600), 0.040, {'Neck2': 1})]),
        ('Wool_Neck|Neck1', 5, [((-0.080, -0.040, 0.490), 0.040, {'Neck1': 1}), ((-0.095, -0.055, 0.540), 0.068, {'Neck1': 1}),
                                ((-0.070, -0.070, 0.600), 0.040, {'Neck2': 1})])],
    'Sheep': [('Wool_Neck|Neck1', 7, [((0, -0.285, 0.640), 0.120, {'Spine2': 1}), ((0, -0.355, 0.725), 0.122, {'Neck1': 1}),
                                      ((0, -0.425, 0.790), 0.092, {'Neck2': 1}), ((0, -0.465, 0.825), 0.065, {'Head': 1})])],
    'Kid': [('Neck1', 8, [((0, -0.035, 0.370), 0.098, {'Spine2': 1}), ((0, -0.066, 0.455), 0.092, {'Neck1': 1}),
                          ((0, -0.100, 0.535), 0.086, {'Neck2': 1}), ((0, -0.125, 0.590), 0.070, {'Head': 1})])],
    'Pig': [('Head', 10, [((0, -0.200, 0.560), 0.255, {'Spine2': 1}), ((0, -0.285, 0.585), 0.232, {'Neck1': 1}),
                          ((0, -0.355, 0.630), 0.205, {'Neck2': 0.5, 'Head': 0.5}), ((0, -0.420, 0.655), 0.175, {'Head': 1})])],
    'Piglet': [('Head', 9, [((0, -0.010, 0.285), 0.128, {'Spine2': 1}), ((0, -0.055, 0.305), 0.120, {'Neck1': 1}),
                            ((0, -0.095, 0.335), 0.108, {'Head': 1})])],
    'Kitten': [('Head', 8, [((0, 0.012, 0.135), 0.056, {'Spine2': 1}), ((0, -0.008, 0.172), 0.062, {'Neck1': 1}),
                            ((0, -0.026, 0.205), 0.070, {'Head': 1})])],
    'Butterfly': [('Body', 6, [((0, 0.001, 0.0255), 0.0062, {'Body': 1}), ((0, 0.009, 0.0215), 0.0058, {'Body': 1}),
                               ((0, 0.019, 0.0165), 0.0052, {'Body': 1})])],
    'Duck': [('TailFan1', 6, [((0, 0.140, 0.185), 0.046, {'Body': 1}), ((0, 0.185, 0.200), 0.034, {'TailFan1': 1}),
                              ((0, 0.235, 0.208), 0.012, {'TailFan1': 1})])],
    'Goose': [('TailFan1', 6, [((0, 0.195, 0.252), 0.056, {'Body': 1}), ((0, 0.255, 0.272), 0.040, {'TailFan1': 1}),
                               ((0, 0.318, 0.292), 0.014, {'TailFan1': 1})])],
}


def _shells(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        seen.add(v); stack = [v]; comp = [v]
        while stack:
            a = stack.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); stack.append(b); comp.append(b)
        yield comp


def _colour(bm, dl, uvl, group):
    """most common palette cell among the faces of a vertex group (face areas weighted)"""
    votes = {}
    for f in bm.faces:
        if all(f_v[dl].get(group, 0.0) > 0.5 for f_v in f.verts):
            uv = tuple(round(c, 5) for c in f.loops[0][uvl].uv); votes[uv] = votes.get(uv, 0.0) + f.calc_area()
    return max(votes, key=votes.get) if votes else None


def _bridge(bm, dl, uvl, groups, uv, sides, rings):
    pts = [Vector(r[0]) for r in rings]; R = []
    for i, (c, radius, weights) in enumerate(rings):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        e1 = t.cross(Vector((1, 0, 0)));  e1 = e1.normalized() if e1.length > 1e-4 else Vector((0, 0, 1))
        e2 = t.cross(e1).normalized(); ring = []
        for k in range(sides):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / sides                    # staggered rings: faceted like the rest
            v = bm.verts.new(Vector(c) + e1 * (radius * math.cos(a)) + e2 * (radius * math.sin(a)))
            for bone, w in weights.items():
                if bone in groups: v[dl][groups[bone]] = w
            if not v[dl]: v[dl][next(iter(groups.values()))] = 1.0
            ring.append(v)
        R.append(ring)
    faces = []
    for j in range(len(R) - 1):
        for k in range(sides):
            a, b = R[j][k], R[j][(k + 1) % sides]; c, d = R[j + 1][k], R[j + 1][(k + 1) % sides]
            faces += [bm.faces.new((a, b, c)), bm.faces.new((b, d, c))]
    faces += [bm.faces.new(tuple(reversed(R[0]))), bm.faces.new(tuple(R[-1]))]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces:
        f.smooth = False
        for loop in f.loops: loop[uvl].uv = uv


def apply(ob, asset):
    parts = asset.split('_'); species = parts[1]
    if species not in BRIDGES and species != 'Rooster': return
    bm = bmesh.new(); bm.from_mesh(ob.data); dl = bm.verts.layers.deform.verify(); uvl = bm.loops.layers.uv.active
    groups = {g.name: g.index for g in ob.vertex_groups}
    added = 0
    if species == 'Rooster':
        tail = groups['TailFan2']
        feathers = [c for c in _shells(bm) if all(v[dl].get(tail, 0.0) > 0.5 for v in c)]
        feathers.sort(key=lambda c: -max(v.co.z for v in c))
        spread = (0.0, 0.030, -0.030, 0.017, -0.017, 0.042, -0.042, 0.008)
        for i, comp in enumerate(feathers):
            y0 = min(v.co.y for v in comp); y1 = max(v.co.y for v in comp)
            for v in comp:
                u = (v.co.y - y0) / max(y1 - y0, 1e-6)
                v.co.x = v.co.x * 1.5 + spread[i % len(spread)] * min(1.0, 1.6 * u)       # fanned towards the tips
        print('MODELFIX rooster feathers', len(feathers))
    for colour, sides, rings in BRIDGES.get(species, []):
        uv = None
        for name in colour.split('|'):
            if name in groups:
                uv = _colour(bm, dl, uvl, groups[name])
                if uv: break
        if uv is None:                                                   # wool parts are bound to their bone: take its colour
            bone = next(iter(rings[1][2])); uv = _colour(bm, dl, uvl, groups[bone])
        before = len(bm.faces)
        _bridge(bm, dl, uvl, groups, uv, sides, rings); added += len(bm.faces) - before
    bm.to_mesh(ob.data); bm.free()
    print('MODELFIX', species, 'bridge tris added', added)
