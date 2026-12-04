# ground_check.py - no animal may float or sink: every frame of every shipped clip of art/Farm_Animals/Blend is measured.
#   PYTHONUTF8=1 blender --background --factory-startup --python ground_check.py -- [Species ...]
# body : lowest vertex of the whole animal (FLOAT = nothing touches the ground, SINK = goes under it)
# feet : a foot that never touches the ground during a standing clip (hovering paw)
# Airborne clips (flight, jumps, running gaits with a flight phase, swimming) are only checked for sinking.
import bpy, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ART = os.path.join(REPO, 'art', 'Farm_Animals')
AIR = ('Fly', 'Run', 'Hop', 'Jump', 'Pounce', 'Play_Hop', 'Trot', 'Scurry', 'Swim', 'On_Flower', 'Perch_Idle')
LIFTED = ('Paw_Ground', 'Lie_Down', 'Lie_Idle', 'Sleep', 'Stand_Up', 'Sit_Idle', 'Curl_Up', 'Play_Bow', 'Hit_React', 'Walk', 'Crawl')
FLYING_SPECIES = ('Bee', 'Butterfly')
wanted = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
names = wanted or sorted(f[4:-6] for f in os.listdir(os.path.join(ART, 'Blend')) if f.endswith('.blend'))
problems = []
for name in names:
    ev = os.path.join(ART, 'Meshes', f'FMS_{name}.events.json')
    clips = list(json.load(open(ev))['clips']) if os.path.isfile(ev) else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(ART, 'Blend', f'FMS_{name}.blend'), link=False) as (s, d):
        d.collections = list(s.collections); d.actions = list(s.actions)
    sc = bpy.context.scene; objs = []
    for c in d.collections:
        sc.collection.children.link(c); objs += list(c.all_objects)
    rig = next((o for o in objs if o.type == 'ARMATURE'), None)
    meshes = [o for o in objs if o.type == 'MESH' and not o.name.endswith(('_Low1', '_LOD1', '_Col'))]
    if rig is None or not meshes: print(f'{name}: no rig in blend'); continue
    # foot vertex sets: dominant vertex group is a foot bone
    feet = {}
    for o in meshes:
        gn = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            if not v.groups: continue
            g = max(v.groups, key=lambda g: g.weight); n = gn[g.group]
            if 'Foot' in n: feet.setdefault(n, []).append((o.name, v.index))
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]; H = max(zs) - min(zs)
    tf = max(0.006, 0.012 * H); ts = max(0.012, 0.022 * H)
    rows = []
    for act in sorted(d.actions, key=lambda a: a.name):
        key = act.name.split('_', 1)[1] if act.name.startswith(name + '_') else None
        if key is None or (clips and key not in clips): continue
        for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)   # partial takes
        ad = rig.animation_data or rig.animation_data_create(); ad.action = act; ad.action_slot = act.slots[0]
        lows = []; flow = {k: [] for k in feet}
        for f in range(int(act.frame_start), int(act.frame_end) + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); co = {}
            for o in meshes:
                e = o.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
                co[o.name] = [(M @ v.co).z for v in me.vertices]; e.to_mesh_clear()
            lows.append(min(min(c) for c in co.values()))
            for k, vs in feet.items(): flow[k].append(min(co[o][i] for o, i in vs))
        airborne = key in AIR or name in FLYING_SPECIES
        hi = max(lows); lo = min(lows); msg = []
        if not airborne and hi > tf: msg.append(f'FLOAT body up to {hi*100:.1f} cm (frame {lows.index(hi)})')
        if lo < -ts and key != 'Swim': msg.append(f'SINK {-lo*100:.1f} cm (frame {lows.index(lo)})')
        if not airborne and key not in LIFTED:
            hov = {k: min(v) for k, v in flow.items() if min(v) > tf}
            if hov: msg.append('HOVERING feet ' + ', '.join(f'{k} {z*100:.1f} cm' for k, z in sorted(hov.items())))
        if key in ('Walk', 'Crawl') and feet:
            worst = max(min(v[i] for v in flow.values()) for i in range(len(lows)))
            if worst > tf: msg.append(f'WALK with all feet off the ground by {worst*100:.1f} cm')
        if msg: rows.append(f'  {key:12s} ' + '; '.join(msg))
    print(f'GROUND {name:10s} height {H*100:5.1f} cm  clips checked {sum(1 for a in d.actions if a.name.startswith(name + "_"))}  problems {len(rows)}')
    for r in rows: print(r)
    problems += [(name, r) for r in rows]
print(f'GROUND TOTAL species {len(names)} clips with problems {len(problems)}')
