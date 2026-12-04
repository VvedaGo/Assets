# large_rework.py - store rework of the large single-mesh animals (Horse, Foal, Donkey, Bull, Calf) on top of their own
# rig scripts: the full behaviour set of quad_clips and straight weight-bearing forelegs.
#   PYTHONUTF8=1 blender --background --factory-startup --python large_rework.py -- <Species> anim|export
import sys, os, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NAME, CMD = sys.argv[sys.argv.index('--') + 1:][:2]; low = NAME.lower()
REPO = os.path.abspath(os.path.join(ROOT, '..', '..', '..'))
for p in (os.path.join(REPO, 'Tools', 'blender'), HERE, os.path.join(ROOT, NAME)):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
from mathutils import Vector
import animal_anim as an, animal_export as ax, quad_clips as qc
rs = importlib.import_module('rig_' + low); scl = importlib.import_module(low + '_clips')
if NAME in ('Horse', 'Foal', 'Donkey'): scl = rs.hc
SP = rs.HORSE if hasattr(rs, 'HORSE') else rs.SP

VOICE = {'Horse': ('Neigh', 'Neigh'), 'Foal': ('Neigh', 'Neigh'), 'Donkey': ('Bray', 'HeeHaw'), 'Bull': ('Bellow', 'Moo'),
         'Calf': ('Moo', 'Moo')}
RUN_T = {'Horse': 0.65, 'Foal': 0.5, 'Donkey': 0.6, 'Bull': 0.75, 'Calf': 0.55}
EXTRA = [('Idle_Look', 4.0, True), ('Hit_React', 0.7, False)]
# lying down and sleeping were rejected in review for the long-legged single-mesh animals; generated but not shipped
UNSHIPPED = [('Lie_Down', 2.0, False), ('Lie_Idle', 4.0, True), ('Sleep', 4.0, True), ('Stand_Up', 1.9, False)]
OWN = list(SP['clips']); _build = scl.build_clips
T = RUN_T[NAME]; walk = SP['gait']['Walk']
SP['gait']['Run'] = dict(T=T, duty=0.26, speed=round(walk['speed'] * 3.0, 2), lift=walk['lift'] * 1.8, flick=(30, 20), crouch=0.012,
                         roll=0.0, rock=4.0, phases={'HindL': 0.0, 'HindR': 0.08, 'FrontL': 0.38, 'FrontR': 0.46},
                         nod=6.0, tail=(8.0, 12.0, 15.0), ear=6.0)
have = {c for c, _, _ in OWN}
SP['clips'] = OWN + [c for c in EXTRA + [('Run', T, True), (VOICE[NAME][0], 2.0, False)] if c[0] not in have]
REMOVED = ('Lie_Idle',) if NAME == 'Calf' else ()          # rejected in review, removed on the owner's decision
lim = dict(SP['limits']); lim.update({'HindUpper': dict(x=(-105, 80), z=(-35, 35)), 'FrontFoot': dict(x=(-110, 120)),
                                      'HindFoot': dict(x=(-125, 128)), 'Head': dict(x=(-52, 80), z=(-60, 60)),
                                      'Pelvis': dict(x=(-31, 31), y=(-15, 15), z=(-15, 15))})
if NAME == 'Calf': lim['HindFoot'] = dict(x=(-125, 145))
SP['limits'] = lim


def build_clips(sk, sp):
    hip = sk.rest['FrontUpper.L'].translation.z
    sk.straight_front = {'Bull': 0.010, 'Calf': 0.022}.get(NAME, 0.010) * hip
    own = _build(sk, dict(sp, clips=OWN))                 # also installs the species' rest-offset IK where it has one
    q = dict(scale=hip, belly=['Pelvis', 'Spine1', 'Spine2'], voice=VOICE[NAME], jaw=24, look={'Bull': 17.0, 'Calf': 24.0}.get(NAME, 28.0), hit={'Calf': 0.45}.get(NAME, 1.0))
    sp['quad'] = q
    sp['gait']['Run']['hop'] = 0.13 * hip
    qc.tune(sk, q)
    new = qc.build(sk, dict(sp, clips=sp['clips'] + [c for c in UNSHIPPED if c[0] not in {n for n, _, _ in sp['clips']}]), qc.gait_overlay)
    shipped = {n for n, _, _ in sp['clips']} - {n for n, _, _ in OWN}
    own.update({n: c for n, c in new.items() if n in shipped})            # the calf keeps its own accepted Lie_Idle
    return own


scl.build_clips = build_clips
if NAME in ('Horse', 'Foal', 'Donkey'):
    import straight_fore as sf
    sf.hook(scl, ('Graze',))                              # no wrist bend in the weight-bearing foreleg, grazing included
os.makedirs(rs.CHECK, exist_ok=True)
rig_fn = getattr(rs, 'rig_stage', None) or rs.rig
export = CMD == 'export'
B = rig_fn(os.path.join(rs.ART, 'Textures') if export else os.path.join(rs.CHECK, 'tex'))
sk, clips, acts, rep = rs.anim(B)
# rs.anim writes the species' own clips; the added ones are written here with the same writer
for c, _, _ in SP['clips']:
    if c not in acts:
        acts[c] = an.write_action(B['rig'], f"{NAME}_{c}", clips[c]['frames'], clips[c]['loop'], clips[c]['bones'])
SP['clips'] = [c for c in SP['clips'] if c[0] not in REMOVED]       # the rig script still measures them, nothing ships them
for n_ in REMOVED: acts.pop(n_, None); clips.pop(n_, None)
if not export:
    json.dump(rep, open(os.path.join(ROOT, NAME, 'metrics_report.json'), 'w'), indent=1, default=str)
    rs.clip_strips(B, clips, acts); print('CHECK', rs.CHECK)
else:
    al = [acts[c] for c, _, _ in SP['clips']]
    fbx = rs.export_nla(B['rig'], B['ob'], al, os.path.join(rs.ART, 'Meshes', rs.ASSET + '.fbx'))
    summ = ax.fbx_summary(fbx); cmp_ = ax.reimport_compare(fbx, B['rig'], B['ob'], al)
    rs.events_json(clips, os.path.join(rs.ART, 'Meshes', rs.ASSET + '.events.json'))
    an.assign(B['rig'], None)
    for pb in B['rig'].pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    data = {B['coll'], B['ob'], B['rig'], B['ob'].data, B['rig'].data, B['mat'], B['img']} | set(al)
    bpy.data.libraries.write(os.path.join(rs.ART, 'Blend', rs.ASSET + '.blend'), data, fake_user=True, path_remap='ABSOLUTE')
    json.dump(dict(asset=rs.ASSET, clips=rep, export=dict(fbx=fbx, summary=summ, reimport=cmp_)),
              open(os.path.join(ROOT, NAME, 'metrics_report.json'), 'w'), indent=1, default=str)
    print('DONE', NAME)
