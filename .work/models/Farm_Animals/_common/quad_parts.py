# quad_parts.py - small geometry added to a rigged four-legged animal by quad_rework.py (build scripts stay untouched):
# faceted joint balls hidden inside the straight legs (they fill the notch of a folded knee / ankle) and a dark mouth
# interior riding on the jaw (hidden in the head while the mouth is shut).
import math
from collections import Counter
import bpy, bmesh
from mathutils import Vector, Matrix
import pack_common as pc


def _world(ob):
    bpy.context.view_layer.update()
    return [ob.matrix_world @ v.co for v in ob.data.vertices]


def _main_uv(ob):
    uvl = ob.data.uv_layers.active.data
    return Counter(tuple(round(c, 5) for c in uvl[p.loop_start].uv) for p in ob.data.polygons).most_common(1)[0][0]


def _object(name, verts, faces, uv, mat, coll, rig, bone):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    layer = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.smooth = False
        for lp in f.loops: lp[layer].uv = uv
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.vertex_groups.new(name=bone).add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
    return ob


def _ball(c, r, n=6):
    rings = [[c + Vector((r * w * math.cos(2 * math.pi * k / n), r * w * math.sin(2 * math.pi * k / n), r * h)) for k in range(n)]
             for h, w in ((-0.78, 0.64), (0.0, 1.0), (0.78, 0.64))]
    verts = [v for ring in rings for v in ring]; faces = [list(range(n))[::-1], [2 * n + k for k in range(n)]]
    for j in range(2):
        for k in range(n):
            a = j * n + k; b = j * n + (k + 1) % n; faces.append([a, b, b + n, a + n])
    return verts, faces


def joints(asset, obs, pivots, mat, coll, rig, bone_of):
    out = {}
    for side in ('.L', '.R'):
        for kind in ('Front', 'Hind'):
            lower = obs[kind + 'Lower' + side]; pts = _world(lower)
            for tag, joint, bone in (('Knee', kind + 'Lower' + side, kind + 'Upper' + side),
                                     ('Ankle', kind + 'Foot' + side, kind + 'Lower' + side)):
                c = pivots[joint]
                z = min((p.z for p in pts), key=lambda v: abs(v - c.z))
                ring = [p for p in pts if abs(p.z - z) < 0.012]
                mid = sum(ring, Vector()) / len(ring)
                r = sum(math.hypot(p.x - mid.x, p.y - mid.y) for p in ring) / len(ring)
                centre = Vector((mid.x, mid.y, c.z + (0.002 if tag == 'Ankle' else 0.0)))
                v, f = _ball(centre, r * 0.93)
                name = f'{tag}{kind}{side}'
                out[name] = _object(f'{asset}_{name}', v, f, _main_uv(lower), mat, coll, rig, bone_of(bone))
    return out


def mouth(asset, obs, mat, coll, rig, uv):
    jaw = obs['Jaw']; pts = _world(jaw)
    c = sum(pts, Vector()) / len(pts)
    h = max(p.z for p in pts) - min(p.z for p in pts)
    verts = [c + Vector(((p.x - c.x) * 0.76, (p.y - c.y) * 0.80, (p.z - c.z) * 0.70)) + Vector((0, 0, 0.34 * h)) for p in pts]
    faces = [list(p.vertices) for p in jaw.data.polygons]
    return {'Mouth': _object(f'{asset}_Mouth', verts, faces, uv, mat, coll, rig, 'Jaw')}


def copies(parts):
    out = {}
    for k, o in parts.items():
        c = o.copy(); c.data = o.data.copy(); c.name = o.name + '_tmpLow'
        for col in o.users_collection: col.objects.link(c)
        out[k] = c
    return out
