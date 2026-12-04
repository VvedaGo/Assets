# pets_rework.py - rework step of the cow and the pets on top of their own rig scripts (straight weight-bearing forelegs).
#   PYTHONUTF8=1 blender --background --factory-startup --python pets_rework.py -- <Species> anim
import sys, os, math, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NAME, CMD = sys.argv[sys.argv.index('--') + 1:][:2]; low = NAME.lower()
REPO = os.path.abspath(os.path.join(ROOT, '..', '..', '..'))
for p in (os.path.join(REPO, 'Tools', 'blender'), HERE, os.path.join(ROOT, NAME)):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
import animal_anim as an, straight_fore as sf, quad_clips as qc, animal_finish as af
if NAME == 'Cow':
    rs = importlib.import_module('build_cow'); scl = importlib.import_module('cow_clips'); make = rs.build
    importlib.reload = lambda m: m                      # build_cow.anim reloads cow_clips; keep the hooked module
else:
    rs = importlib.import_module('rig_' + low); scl = next(m for m in (getattr(rs, n) for n in dir(rs)) if getattr(m, '__name__', '') == low + '_clips')
    importlib.reload = lambda m: m
    make = rs.rig_model

VOICE = {'Dog': ('Bark', 'Woof'), 'Puppy': ('Bark', 'Yip'), 'Cat': ('Meow', 'Meow'), 'Kitten': ('Meow', 'Mew'), 'Fox': ('Yip', 'Yip')}
EXTRA = [('Idle_Look', 4.0, True), ('Lie_Down', 1.5, False), ('Lie_Idle', 4.0, True), ('Sleep', 4.0, True),
         ('Stand_Up', 1.4, False), ('Hit_React', 0.6, False)]


def behaviour(module):
    """adds the shared behaviour set after the species' own clips (its own clips are not replaced)"""
    build = module.build_clips

    def wrapped(sk, sp):
        own = list(sp['clips']); out = build(sk, sp)
        have = {c for c, _, _ in own}; walk = sp['gait'].get('Walk') or sp['gait']['Trot']
        T = round(max(0.36, walk['T'] * 0.55) * 30) / 30.0
        speed = walk['speed'] if 'speed' in walk else walk['stride'] / walk['T']          # the dog table gives the stride
        hip = sk.rest['FrontUpper.L'].translation.z
        sp['gait']['Run'] = dict(T=T, duty=0.26, speed=round(speed * 2.6, 2), lift=(max(walk['lift']) if isinstance(walk['lift'], (tuple, list)) else walk['lift']) * 1.7, flick=(28, 18),
                                 crouch=0.02 * hip, roll=0.0, rock=7.0, hop=0.16 * hip,
                                 phases={'HindL': 0.0, 'HindR': 0.07, 'FrontL': 0.40, 'FrontR': 0.47},
                                 nod=5.0, tail=(6.0, 9.0, 12.0), ear=6.0)
        voice = VOICE[NAME]
        skip = ('Lie_Down', 'Lie_Idle', 'Sleep', 'Stand_Up')      # rejected in review for dogs, cats and the fox
        add = [c for c in EXTRA + [('Run', T, True), (voice[0], 1.4, False)] if c[0] not in have and c[0] not in skip]
        sp['clips'] = own + add
        lim = dict(sp['limits']); lim.update({'HindUpper': dict(x=(-110, 85), z=(-35, 35)), 'FrontFoot': dict(x=(-90, 120)), 'Head': dict(x=(-55, 80), z=(-60, 60)),
                                              'Pelvis': dict(x=(-31, 31), y=(-15, 15), z=(-15, 15))})
        sp['limits'] = lim
        q = dict(scale=hip, belly=['Pelvis', 'Spine1', 'Spine2'], voice=voice, jaw=24, sphinx=True, look=16.0 if NAME == 'Kitten' else 40.0,
                 hit=0.4 if NAME == 'Kitten' else 1.0)
        if 'Lie_Idle' in have: q['lie_frame'] = out['Lie_Idle']['frames'][0]
        if NAME == 'Dog': q['belly'] = q['belly'] + ['FrontUpper.L', 'FrontUpper.R']      # its shoulders hang below the chest
        sp['quad'] = q
        qc.tune(sk, q)
        q['sleep'] = qc.sleep_head(sk, q, q.get('lie_frame') or qc.lie_pose(sk, q))
        if NAME in ('Puppy', 'Kitten'): q['sleep'] = (24, 0, -6, -16)      # big baby heads: only a droop to the side
        new = qc.build(sk, dict(sp, clips=sp['clips'] + [c for c in EXTRA if c[0] in skip]), qc.gait_overlay)
        for name, C in new.items():
            if name not in have and name not in skip: out[name] = C
        for name, T_, loop in add:
            out[name]['loop'] = loop; out[name].setdefault('bones', None); out[name].setdefault('extra', {})
        return out
    module.build_clips = wrapped


if NAME == 'Fox': sf.SINK = 0.012                              # keep its paws on the ground rather than perfectly straight
if NAME in VOICE: behaviour(scl)
sf.hook(scl, ('Eat', 'Drink', 'Graze', 'Moo') if NAME == 'Cow' else ())      # after behaviour(): the added Run too

if NAME == 'Kitten':                              # the pounce needs a visible leap
    _hooked = scl.build_clips

    def leaping(sk, sp):
        out = _hooked(sk, sp); fr = out['Pounce']['frames']; N = len(fr) - 1
        H = sk.rest['FrontUpper.L'].translation.z
        for f, p in enumerate(fr):
            u = (f / N - 0.36) / 0.34
            if 0.0 < u < 1.0:
                arc = math.sin(math.pi * u)
                an.raise_body(sk, p, 1.5 * H * arc); p['Pelvis'][1][0] += math.radians(24 * math.sin(2 * math.pi * u) - 4 * arc)
                for s in ('L', 'R'):
                    an.rot(p, 'FrontUpper.' + s, x=-34 * arc); an.rot(p, 'HindUpper.' + s, x=30 * arc)
        return out
    scl.build_clips = leaping

# lying clips rejected in review and removed on the owner's decision
REMOVED = {'Cow': ('Lie_Down', 'Lie_Idle', 'Stand_Up', 'Sleep'), 'Cat': ('Lie_Idle',), 'Fox': ('Lie_Idle',)}.get(NAME, ())

export = CMD == 'export'
check = getattr(rs, 'CHECK', os.path.join(os.environ.get('TEMP', '/tmp'), 'FarmAnimals_check_' + low))
os.makedirs(check, exist_ok=True)
B = make(os.path.join(rs.ART, 'Textures') if export else os.path.join(check, 'tex'))
res = rs.anim(B)
clips, acts = (res[1], res[2]) if len(res) == 4 else (res[0], res[1])
sc = B['sc']; rig = B['rig']
if NAME == 'Ladybug':                                  # the small hind wings are scaled up while flying
    af.scale_bones(rig, acts, ('Wing.L', 'Wing.R'), {'Fly': 1.75})
if REMOVED:                                           # the rig script still measures them, nothing ships them
    table = B['SP'] if 'SP' in B else rs.SP
    table['clips'] = [c for c in table['clips'] if c[0] not in REMOVED]
    for n_ in REMOVED: acts.pop(n_, None); clips.pop(n_, None)
if 'obs' in B and af.add_eye_bones(rig, B['obs']):
    af.eye_lids(rig, acts); print('EYELIDS')
if NAME == 'Hedgehog':                                        # the rolled-up ball rests on the ground
    af.ground_action(sc, rig, list(B['obs'].values()), acts['Curl_Up'])
    print('GROUNDED Curl_Up')
for key in sf.GAITS:
    if key not in acts: continue
    act = acts[key]; an.assign(rig, act); rows = []
    for f in range(int(act.frame_end)):
        sc.frame_set(f); bpy.context.view_layer.update()
        h = rig.pose.bones['FrontUpper.L'].head; k = rig.pose.bones['FrontLower.L'].head; a = rig.pose.bones['FrontFoot.L'].head
        t = (h.z - k.z) / (h.z - a.z) if abs(h.z - a.z) > 1e-6 else 0
        rows.append((f, h.y + (a.y - h.y) * t - k.y, (h - k).length + (k - a).length))
    st = set(clips[key]['extra']['stance']['FrontL']); L = rows[0][2]
    v = [r[1] / L * 100 for r in rows if r[0] in st]
    print(f'KNEE {NAME} {key}: stance mean {sum(v)/len(v):5.1f}% max {max(v):5.1f}% of leg')
an.assign(rig, None)
if CMD == 'strips':
    for key in ('Lie_Down', 'Lie_Idle', 'Sleep', 'Run'):
        if key not in acts: continue
        act = acts[key]; N = int(act.frame_end); an.assign(rig, act)
        st = [(lambda f=round(i * N / 7): (sc.frame_set(f), bpy.context.view_layer.update())) for i in range(8)]
        rs.strip(B, st, os.path.join(check, f'rework_{key}.png'), (1.0, -0.45, 0.2))
    an.assign(rig, None); print('CHECK', check)
if export:
    SP = B['SP'] if 'SP' in B else rs.SP
    al = [acts[c] for c, _, _ in SP['clips']]
    if NAME == 'Cow':
        X = rs.do_export(B, acts, clips, res[3], 'nla', True)
        rs.events_json(clips, os.path.join(rs.ART, 'Meshes', rs.ASSET + '.events.json'))
        data = {B['coll'], B['ob'], B['rig'], B['ob'].data, B['rig'].data, B['mat'], B['img']} | set(al)
        print('takes ok', X['takes_ok'], 'vertex error', max(v for v in X['reimport']['max_vertex_error_m'].values() if v is not None))
    else:
        if 'tmp' in B: bpy.data.objects.remove(B['tmp'], do_unlink=True)
        body = af._join(list(B['obs'].values()), rs.ASSET); parts = [body]          # one skinned mesh per animal
        fbx = os.path.join(rs.ART, 'Meshes', rs.ASSET + '.fbx')
        tool = rs if hasattr(rs, 'export_nla') else rs.rb                       # the butterfly borrows the bee's exporter
        tool.export_nla(rig, parts, al, fbx)
        X = tool.reimport_check(fbx, rig, parts, al)
        if hasattr(rs, 'events_json'):                                          # signatures differ; the bee has no events
            import inspect
            known = {'sp': SP, 'SP': SP, 'clips': clips, 'path': os.path.join(rs.ART, 'Meshes', rs.ASSET + '.events.json')}
            rs.events_json(*[known[a] for a in inspect.signature(rs.events_json).parameters])
        coll = B['coll']
        data = {coll} | set(coll.objects) | {o.data for o in coll.objects if o.data} | {B['mat'], B['img']} | set(al)
        print('vertex error', max(v for v in X['max_vertex_error_m'].values() if v is not None), 'missing', X['missing_parts'])
    an.assign(rig, None)
    for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.data.libraries.write(os.path.join(rs.ART, 'Blend', rs.ASSET + '.blend'), data, fake_user=True, path_remap='ABSOLUTE')
    print('DONE', NAME, [a.name for a in al])
