# model_check.py - the models themselves (rest pose of art/Farm_Animals/Blend): one sheet per species seen from the front,
# left side, back, three quarters and top, plus mesh facts (triangles, degenerate faces, loose vertices, unweighted
# vertices, open edges, separate shells, height of the lowest vertex).
#   PYTHONUTF8=1 blender --background --factory-startup --python model_check.py -- <out dir> [Species ...]
import bpy, bmesh, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ART = os.path.join(REPO, 'art', 'Farm_Animals'); sys.path.insert(0, HERE)
import animal_render as rn
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
names = argv[1:] or sorted(f[4:-6] for f in os.listdir(os.path.join(ART, 'Blend')) if f.endswith('.blend'))
report = {}
for name in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(ART, 'Blend', f'FMS_{name}.blend'), link=False) as (s, d):
        d.collections = list(s.collections)
    sc = bpy.context.scene; objs = []
    for c in d.collections: sc.collection.children.link(c); objs += list(c.all_objects)
    rig = next((o for o in objs if o.type == 'ARMATURE'), None)
    if rig:
        rig.data.pose_position = 'REST'
    meshes = [o for o in objs if o.type == 'MESH' and not o.name.endswith(('_Low1', '_LOD1', '_Col'))]
    for o in objs:
        if o.type == 'MESH' and o not in meshes: o.hide_render = True
    bpy.context.view_layer.update()
    r = dict(meshes=len(meshes), tris=0, degenerate=0, loose=0, unweighted=0, open_edges=0, shells=0)
    zmin = 1e9; zmax = -1e9
    for o in meshes:
        bm = bmesh.new(); bm.from_mesh(o.data)
        r['tris'] += sum(len(f.verts) - 2 for f in bm.faces)
        r['degenerate'] += sum(1 for f in bm.faces if f.calc_area() < 1e-10)
        r['loose'] += sum(1 for v in bm.verts if not v.link_faces)
        r['open_edges'] += sum(1 for e in bm.edges if len(e.link_faces) == 1)
        seen = set()
        for v in bm.verts:
            if v in seen: continue
            r['shells'] += 1; st = [v]; seen.add(v)
            while st:
                a = st.pop()
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in seen: seen.add(b); st.append(b)
        bm.free()
        r['unweighted'] += sum(1 for v in o.data.vertices if not v.groups)
        for v in o.data.vertices:
            z = (o.matrix_world @ v.co).z; zmin = min(zmin, z); zmax = max(zmax, z)
    r['min_z_cm'] = round(zmin * 100, 2); r['height_cm'] = round((zmax - zmin) * 100, 1)
    report[name] = r
    rn.setup_workbench(sc, 480, 400); g = rn.ground(sc); cam = rn.camera(sc); cam.data.clip_start = 0.0005; pts = rn.mesh_points(meshes); tiles = []
    for view in ((0.0, -1.0, 0.12), (1.0, 0.0, 0.08), (0.0, 1.0, 0.18), (0.8, -0.8, 0.35), (0.02, -0.12, 1.0)):
        rn.fit(sc, cam, pts, view, (0.9, 0.9)); p = os.path.join(OUT, 'tile.png'); rn.render_to(sc, p); tiles.append(rn.load_px(p)); os.remove(p)
    rn.compose(tiles, 5, os.path.join(OUT, f'{name}.png'))
    print('MODEL', name, r)
json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1)
