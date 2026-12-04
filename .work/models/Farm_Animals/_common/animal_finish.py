# animal_finish.py - delivery step shared by the rigged animals: the part meshes (one rigid vertex group each) become
# ONE skinned mesh "<asset>" plus a reduced "<asset>_Low1" (Unity LOD1), and extra palette atlases give colour variants.
# LOD1: authored by the species build script (build_low). Fallback draft: collapse decimation per part, re-snapped to the
# palette cell of the visible LOD0 surface. Check the LOD0 | LOD1 sheet close up before accepting a species.
import os
from collections import Counter
import bpy, bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import pack_common as pc
import model_fix


def _tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def _apply_world(ob):
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.matrix_parent_inverse = Matrix.Identity(4); ob.matrix_basis = Matrix.Identity(4)


def _decimated(src, coll, rig, ratio, keep_below):
    ob = src.copy(); ob.data = src.data.copy(); ob.name = src.name + '_tmpLow'; coll.objects.link(ob)
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    if _tris(ob) > keep_below:
        mod = ob.modifiers.new('dec', 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio; mod.use_collapse_triangulate = True
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        # palette re-snap: 4 samples per face cast back onto LOD0
        bs = bmesh.new(); bs.from_mesh(src.data); bs.faces.ensure_lookup_table(); suv = bs.loops.layers.uv.active
        tree = BVHTree.FromBMesh(bs)
        bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.active; bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median(); n = f.normal; votes = Counter()
            for q in [c] + [c.lerp(v.co, 0.55) for v in f.verts[:3]]:
                hit = tree.ray_cast(q + n * 0.02, -n, 0.06)
                if hit[2] is None: hit = tree.find_nearest(q)
                if hit[2] is not None: votes[tuple(bs.faces[hit[2]].loops[0][suv].uv)] += 1
            if votes:
                uv = votes.most_common(1)[0][0]
                for lp in f.loops: lp[uvl].uv = uv
            f.smooth = False
        bm.to_mesh(ob.data); bm.free(); bs.free()
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    return ob


def _join(obs, name):
    for o in obs: _apply_world(o)
    first = obs[0]
    if len(obs) > 1:
        with bpy.context.temp_override(object=first, active_object=first, selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
    first.name = name; first.data.name = name
    model_fix.apply(first, name)                      # gap fillers and tail corrections from the model review
    return first


def finish(asset, coll, rig, parts, low_parts=None, ratio=0.5, keep_below=24):
    """parts: dict name -> rigged part object (consumed); low_parts: authored LOD1 parts (preferred; otherwise a
    decimated draft is made, which shatters lumpy shapes). Returns (body, low, report)"""
    obs = list(parts.values())
    low = list(low_parts.values()) if low_parts else [_decimated(o, coll, rig, ratio, keep_below) for o in obs]
    body = _join(obs, asset); lod = _join(low, asset + '_Low1')
    for o in (body, lod):
        if o.parent != rig: o.parent = rig
    rep = dict(parts_joined=len(obs), lod0_tris=_tris(body), lod1_tris=_tris(lod),
               vertex_groups=len(body.vertex_groups), unweighted=sum(1 for v in body.data.vertices if not v.groups))
    rep['lod1_pct'] = round(100 * rep['lod1_tris'] / rep['lod0_tris'])
    print('FINISH', rep)
    return body, lod, rep


def ground_action(sc, rig, meshes, act, bone='Pelvis', tol=0.004):
    """moves the body bone of every frame that hovers or sinks so that the lowest vertex rests on the ground"""
    from bpy_extras import anim_utils
    from mathutils import Vector
    ad = rig.animation_data or rig.animation_data_create(); ad.action = act; ad.action_slot = act.slots[0]
    cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0])
    path = f'pose.bones["{bone}"].location'
    curves = [cb.fcurves.find(path, index=i) or cb.fcurves.new(path, index=i, group_name=bone) for i in range(3)]
    R = rig.data.bones[bone].matrix_local.to_3x3().transposed()
    fix = []
    for f in range(int(act.frame_start), int(act.frame_end) + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); low = 1e9
        for o in meshes:
            e = o.evaluated_get(dg); me = e.to_mesh(); low = min(low, min((e.matrix_world @ v.co).z for v in me.vertices)); e.to_mesh_clear()
        base = Vector([c.evaluate(f) for c in curves])
        fix.append((f, base + R @ Vector((0, 0, -low)) if abs(low) > tol else base))
    for i, c in enumerate(curves):
        while len(c.keyframe_points): c.keyframe_points.remove(c.keyframe_points[-1], fast=True)
        c.keyframe_points.add(len(fix))
        co = []
        for f, v in fix: co += [float(f), v[i]]
        c.keyframe_points.foreach_set('co', co); c.keyframe_points.foreach_set('interpolation', [1] * len(fix)); c.update()
    sc.frame_set(0)


def scale_bones(rig, acts, bones, table):
    """constant scale keys on bones: table[clip] while it plays, 1 in every other take"""
    from bpy_extras import anim_utils
    for name, act in acts.items():
        cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0]); N = float(act.frame_end)
        for bone in bones:
            v = table.get(name, 1.0)
            for i in range(3):
                path = f'pose.bones["{bone}"].scale'
                fc = cb.fcurves.find(path, index=i) or cb.fcurves.new(path, index=i, group_name=bone)
                while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[-1], fast=True)
                fc.keyframe_points.add(2); fc.keyframe_points.foreach_set('co', [0.0, v, N, v]); fc.update()
    for pb in rig.pose.bones: pb.scale = (1, 1, 1)


def add_eye_bones(rig, obs):
    """gives the eye parts their own upward bones under Head (the clips never pose them, eye_lids scales them)
    -> True when the species has separate eye parts"""
    names = [n for n in ('Eye.L', 'Eye.R') if n in obs]
    if len(names) != 2 or 'Eye.L' in rig.data.bones: return False
    bpy.context.view_layer.update()
    pos = {}
    for n in names:
        pts = [obs[n].matrix_world @ v.co for v in obs[n].data.vertices]
        pos[n] = rig.matrix_world.inverted() @ (sum(pts, pts[0] * 0) / len(pts))
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.scene.objects: o.select_set(o == rig)
    bpy.ops.object.mode_set(mode='EDIT')
    for n in names:
        eb = rig.data.edit_bones.new(n); eb.head = pos[n]; eb.tail = pos[n].copy(); eb.tail.z += 0.02
        eb.align_roll(eb.head.cross(eb.head) + type(eb.head)((1, 0, 0)).cross(type(eb.head)((0, 0, 1))))
        eb.parent = rig.data.edit_bones['Head']; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for n in names:
        rig.pose.bones[n].rotation_mode = 'XYZ'
        o = obs[n]
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        o.vertex_groups.new(name=n).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    return True


def eye_lids(rig, acts, closed=('Sleep',), slit=0.14, shrink=0.85):
    """bones Eye.L / Eye.R (pointing up) are scaled along their axis: slit in the sleeping clips, 1 in every other take"""
    from bpy_extras import anim_utils
    for name, act in acts.items():
        cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0]); N = float(act.frame_end)
        for bone in ('Eye.L', 'Eye.R'):
            for i in range(3):
                v = (slit if i == 1 else shrink) if name in closed else 1.0      # slightly narrower: the lid stays on the head
                fc = cb.fcurves.new(f'pose.bones["{bone}"].scale', index=i, group_name=bone); fc.keyframe_points.add(2)
                fc.keyframe_points.foreach_set('co', [0.0, v, N, v]); fc.update()
    for pb in rig.pose.bones: pb.scale = (1, 1, 1)


def variants(tag, palette, table, tex_dir):
    """table: variant name -> {palette slot: '#RRGGBB'}; writes T_<tag>_<Variant>_BaseColor.png"""
    out = {}
    for name, repl in table.items():
        pal = list(palette)
        for slot, col in repl.items(): pal[slot] = col
        path = os.path.join(tex_dir, f'T_{tag}_{name}_BaseColor.png')
        out[name] = (pc.atlas_image(f'T_{tag}_{name}_BaseColor', path, pal), path)
        print('VARIANT', name, path)
    return out
