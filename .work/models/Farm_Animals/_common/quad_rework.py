# quad_rework.py - store rework of one four-legged species on top of its own rig script: full behaviour set
# (quad_clips), joint balls, mouth interior, eyelids, one skinned mesh and colour variants.
#   PYTHONUTF8=1 blender --background --factory-startup --python quad_rework.py -- <Species> anim|export
# anim   : clips + metrics + clip strips in the species check folder (TEMP)
# export : textures, FBX, events json, .blend, metrics_report.json
import sys, os, json, math, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
args = sys.argv[sys.argv.index('--') + 1:]
NAME, CMD = args[0], args[1]; low_name = NAME.lower()
REPO = os.path.abspath(os.path.join(ROOT, '..', '..', '..'))
for p in (os.path.join(REPO, 'Tools', 'blender'), HERE, os.path.join(ROOT, NAME)):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
from mathutils import Vector
from bpy_extras import anim_utils
import animal_species as asp, animal_anim as an, animal_export as ax, animal_finish as af, quad_clips as qc
import quad_variants as qv, quad_parts as qp, animal_rig as ar, pack_common as pc
rs = importlib.import_module('rig_' + low_name); bs = importlib.import_module('build_' + low_name)
scl = importlib.import_module(low_name + '_clips')

VOICE = {'Ram': ('Bleat', 'Baa'), 'Lamb': ('Bleat', 'Baa'), 'Goat': ('Bleat', 'Meh'), 'Kid': ('Bleat', 'Meh'),
         'Pig': ('Oink', 'Oink'), 'Piglet': ('Oink', 'Oink')}
WOOLLY = ('Ram', 'Lamb')
EXTRA = [('Idle_Look', 4.0, True), ('Lie_Down', 1.6, False), ('Lie_Idle', 4.0, True), ('Sleep', 4.0, True),
         ('Stand_Up', 1.5, False), ('Hit_React', 0.6, False)]

RUN_T = {'Ram': 0.6, 'Lamb': 0.45, 'Goat': 0.55, 'Kid': 0.45, 'Pig': 0.55, 'Piglet': 0.45}
DARK_SLOT = {'Ram': 11, 'Lamb': 8, 'Goat': 8, 'Kid': 8, 'Pig': 7, 'Piglet': 7}          # mouth interior colour (palette slot)

# eyes get their own bones (eyelids: flattened while sleeping)
for key in list(ar.SKELETONS):
    if key != 'Q' and not any(n == 'Eye.L' for n, _ in ar.SKELETONS[key]):
        ar.SKELETONS[key] = list(ar.SKELETONS[key]) + [('Eye.L', 'Head'), ('Eye.R', 'Head')]
rs.BIND.pop('Eye.L', None); rs.BIND.pop('Eye.R', None)


def _exact(fn):
    """the species' own walking gait keeps the exact IK"""
    def run(sk, *a, **k):
        slack, sk.straight = getattr(sk, 'straight', 0.0), 0.0
        try: return fn(sk, *a, **k)
        finally: sk.straight = slack
    return run


for n in dir(scl):
    if n.startswith('gait') or n.endswith('_gait'): setattr(scl, n, _exact(getattr(scl, n)))

_species = rs.species
_clips = scl.build_clips
STATE = {}


def species(obs):
    SP = _species(obs); STATE['own'] = list(SP['clips'])
    walk = SP['gait']['Walk']; T = RUN_T[NAME]
    hip = (Vector(SP['bones']['FrontUpper.L'][0])).z
    SP['gait']['Run'] = dict(T=T, duty=0.24, speed=round(walk['speed'] * 3.0, 2), lift=walk['lift'] * 2.0, flick=(24, 16),
                             crouch=0.012, roll=0.0, hop=0.19 * hip, rock=3.0 if NAME.startswith('Pig') else 6.0,
                             phases={'HindL': 0.0, 'HindR': 0.07, 'FrontL': 0.36, 'FrontR': 0.43},
                             nod=6.0, tail=(9.0, 13.0, 15.0), ear=9.0, wool=2.4 if NAME in WOOLLY else 0.6)
    SP['bones']['Eye.L'] = (tuple(obs['Eye.L'].matrix_world.translation),
                            tuple(obs['Eye.L'].matrix_world.translation + Vector((0, 0, 0.03))))
    voice = VOICE[NAME]
    have = {c for c, _, _ in SP['clips']}
    SP['clips'] = list(SP['clips']) + [c for c in EXTRA + [('Run', T, True), (voice[0], 1.6, False)] if c[0] not in have]
    lim = dict(SP['limits']); lim['HindUpper'] = dict(x=(-100, 75), z=(-35, 35)); lim['FrontFoot'] = dict(x=(-105, 120))
    lim['HindFoot'] = dict(x=(-120, 128)); lim['FrontFoot'] = dict(x=(-110, 120)); lim['Head'] = dict(x=(-52, 80), z=(-60, 60))
    if NAME == 'Kid': lim['HindLower'] = dict(x=(-20, 170))          # lying: the reversed kid hock opens a little past straight
    SP['limits'] = lim
    SP['quad'] = dict(scale=hip, belly=['Pelvis', 'Spine1', 'Spine2'], voice=voice, jaw=26)
    if NAME == 'Goat':
        SP['quad']['belly'] = SP['quad']['belly'] + ['FrontUpper.L', 'FrontUpper.R']     # its shoulders hang below the barrel
        SP['browse']['body_pitch'] = 0.0                                              # nose-up pitch lifted the front hooves
    SP['quad']['look'] = {'Kid': 30.0, 'Lamb': 32.0, 'Pig': 32.0, 'Piglet': 26.0}.get(NAME, 45.0)
    return SP


def build_clips(sk, sp):
    own = dict(sp, clips=STATE['own'])
    sk.straight_front = 0.044 * sp['quad']['scale']    # walking / running: the forelegs fold only in the swing
    sk.straight = 0.028 * sp['quad']['scale']          # breathing does not buckle the standing knees
    out = _clips(sk, own)
    qc.tune(sk, sp['quad'])
    if NAME in ('Kid', 'Lamb'): sp['quad']['sleep'] = (22, 4, -10, -16)      # big heads: a droop to the side, not into the chest
    out.update(qc.build(sk, sp, qc.gait_overlay))
    return out


rs.species = species
scl.build_clips = build_clips

if NAME in ('Pig', 'Piglet'):                     # rooting: snout to the ground IN FRONT of the legs, not into the chest
    import straight_fore as sf
    _with_rework = scl.build_clips

    def rooting(sk, sp):
        out = _with_rework(sk, sp); sf.straighten_standing(sk, out['Root']); print('STRAIGHT standing Root'); return out
    scl.build_clips = rooting
if NAME == 'Goat':                                # browsing: reach, tug at the leaves and chew instead of a held pose
    _with_rework2 = scl.build_clips

    def browsing(sk, sp):
        out = _with_rework2(sk, sp); fr = out['Browse']['frames']; N = len(fr) - 1
        for f, p in enumerate(fr):
            t = f / N; tug = max(0.0, math.sin(2 * math.pi * 4 * t)) ** 3
            an.rot(p, 'Neck1', x=9 * math.sin(2 * math.pi * t) + 5 * tug, z=14 * math.sin(2 * math.pi * 2 * t))
            an.rot(p, 'Head', x=-16 * tug, z=8 * math.sin(2 * math.pi * 2 * t - 0.7), y=7 * math.sin(2 * math.pi * 4 * t))
            an.chew(p, t, 9, 14, 8)
        return out
    scl.build_clips = browsing


def key_neck_location(act, rig):
    """every take keys Neck1 location (0 outside the species' reach clip), so no offset leaks between FBX takes"""
    cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0])
    path = 'pose.bones["Neck1"].location'
    if any(f.data_path == path for f in cb.fcurves): return
    N = int(act.frame_end)
    for i in range(3):
        fc = cb.fcurves.new(path, index=i, group_name='Neck1'); fc.keyframe_points.add(2)
        fc.keyframe_points.foreach_set('co', [0.0, 0.0, float(N), 0.0]); fc.update()


def main():
    print('===', NAME, 'rework', CMD)
    export = CMD == 'export'
    B = rs.rig_model(os.path.join(rs.ART, 'Textures') if export else os.path.join(rs.CHECK, 'tex'))
    os.makedirs(rs.CHECK, exist_ok=True)
    STATE['pivots'] = {k: o.matrix_world.translation.copy() for k, o in B['obs'].items()}
    clips, acts, rep = rs.anim(B)
    SP = B['SP']
    extra = qp.joints(rs.ASSET, B['obs'], STATE['pivots'], B['mat'], B['coll'], B['rig'], rs.bone_of)
    extra.update(qp.mouth(rs.ASSET, B['obs'], B['mat'], B['coll'], B['rig'], pc.cell_uv(DARK_SLOT[NAME])))
    af.eye_lids(B['rig'], acts)
    B['obs'].update(extra)
    if NAME == 'Goat':                       # its blended knee rings fall outside the belly mask: ground every lying frame
        for key in ('Lie_Down', 'Lie_Idle', 'Sleep', 'Stand_Up'): af.ground_action(B['sc'], B['rig'], list(B['obs'].values()), acts[key])
    for a in acts.values(): key_neck_location(a, B['rig'])
    if not export:
        json.dump(rep, open(os.path.join(ROOT, NAME, 'metrics_report.json'), 'w'), indent=1, default=str)
        rs.clip_strips(B, clips, acts); print('CHECK', rs.CHECK); return
    bpy.data.objects.remove(B['tmp'], do_unlink=True)
    al = [acts[c] for c, _, _ in SP['clips']]
    # no LOD1 here: the ram and lamb wool lobes are already the closed 2n-triangle form, and decimation shatters the rest
    body = af._join(list(B['obs'].values()), rs.ASSET); parts = [body]
    fin = dict(parts_joined=len(B['obs']), lod0_tris=af._tris(body), unweighted=sum(1 for v in body.data.vertices if not v.groups))
    print('FINISH', fin)
    af.variants(bs.TAG, bs.PALETTE, qv.VARIANTS[NAME], os.path.join(rs.ART, 'Textures'))
    fbx = os.path.join(rs.ART, 'Meshes', rs.ASSET + '.fbx')
    rs.export_nla(B['rig'], parts, al, fbx)
    summ = ax.fbx_summary(fbx)
    X = rs.reimport_check(fbx, B['rig'], parts, al)
    rs.events_json(SP, clips, os.path.join(rs.ART, 'Meshes', rs.ASSET + '.events.json'))
    coll = B['coll']
    data = {coll} | set(coll.objects) | {o.data for o in coll.objects if o.data} | {B['mat'], B['img']} | set(al)
    bpy.data.libraries.write(os.path.join(rs.ART, 'Blend', rs.ASSET + '.blend'), data, fake_user=True, path_remap='ABSOLUTE')
    full = dict(asset=rs.ASSET, finish=fin, variants=sorted(qv.VARIANTS[NAME]), tris=B['total'], bones=len(B['rig'].data.bones),
                rig=B['rig_checks'], clips=rep, export=dict(fbx=fbx, takes=[(s['name'], s['frames30']) for s in summ['stacks']],
                                                            limbs=summ['limb_nodes'], roots=summ['roots'], reimport=X))
    json.dump(full, open(os.path.join(ROOT, NAME, 'metrics_report.json'), 'w'), indent=1, default=str)
    print('DONE', NAME)


main()
