# bird_rework.py - rework step of the birds on top of their own rig scripts: Idle_Look, Run (ground birds), Flap, a voice
# clip, Sleep (squatting, head turned back, eyes closed), Hit_React; one skinned mesh.
#   PYTHONUTF8=1 blender --background --factory-startup --python bird_rework.py -- <Species> strips|export
import sys, os, math, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NAME, CMD = sys.argv[sys.argv.index('--') + 1:][:2]; low = NAME.lower()
REPO = os.path.abspath(os.path.join(ROOT, '..', '..', '..'))
for p in (os.path.join(REPO, 'Tools', 'blender'), HERE, os.path.join(ROOT, 'Hen'), os.path.join(ROOT, 'Pigeon'), os.path.join(ROOT, NAME)):
    if p not in sys.path: sys.path.insert(0, p)
sys.path.insert(0, os.path.join(ROOT, NAME))
import bpy
from mathutils import Vector
import animal_anim as an, animal_finish as af
import hen_clips as bt                                      # bird toolkit (body mover, legs, gait)
FLYER = NAME in ('Pigeon', 'Sparrow', 'Crow')                # built on the pigeon rig: they keep Fly, wings stay as authored
if FLYER:
    import rig_pigeon as rs
    sp_mod = importlib.import_module('rig_' + low)
    rs.configure(getattr(sp_mod, NAME.upper()), importlib.import_module('build_' + low))
else:
    rs = importlib.import_module('rig_' + low)

TW = 2 * math.pi
VOICE = {'Hen': ('Cluck', 'Cluck'), 'Chick': ('Peep', 'Peep'), 'Turkey': ('Gobble', 'Gobble'), 'Duck': ('Quack', 'Quack'),
         'Duckling': ('Peep', 'Peep'), 'Goose': ('Honk', 'Honk'), 'Pigeon': ('Coo', 'Coo'), 'Sparrow': ('Chirp', 'Chirp'),
         'Crow': ('Caw', 'Caw'), 'Rooster': None}            # the rooster already crows


def add_clips(sk, sp, out, own):
    have = {c for c, _, _ in own}
    STAND = bt.copy_pose(out['Idle']['frames'][0])
    side = {'L': 1, 'R': -1}; H = sk.rest['Body'].translation.z
    body_mask = sk.W[:, sk.idx['Body']] > 0.5

    # raised and level wing poses (left wing, degrees; verified from the front on the hen, duck, goose and turkey rigs)
    UP, MID = (-40, 45, -105), (-40, -45, -105)

    def wing_pose(p, target, w):
        """blend both wings from where they are towards the target angles (right side mirrored)"""
        if FLYER or w <= 0: return
        for s, sg in side.items():
            if 'WingUpper.' + s not in p: continue
            goal = [math.radians(target[0]), sg * math.radians(target[1]), sg * math.radians(target[2])]
            cur = p['WingUpper.' + s][1]
            p['WingUpper.' + s][1] = [c + (g - c) * w for c, g in zip(cur, goal)]

    def wings(p, spread, beat=0.0):
        if not FLYER: wing_pose(p, MID, min(1.0, spread / 80.0))

    def keyed(T, keys, over):
        N = bt.frames_of(T); frames = []
        for f in range(N + 1):
            t = f / N
            for i in range(len(keys) - 1):
                if keys[i][0] <= t <= keys[i + 1][0]: break
            (t0, p0), (t1, p1) = keys[i], keys[i + 1]
            u = bt.smooth((t - t0) / (t1 - t0)); p = {n: [[a + (b - a) * u for a, b in zip(p0[n][j], p1[n][j])] for j in (0, 1)] for n in p0}
            over(p, t); bt.plant(sk, p); frames.append(p)
        return frames

    def loop(T, base, over, planted=True):
        N = bt.frames_of(T); frames = []
        for f in range(N):
            p = bt.copy_pose(base); over(p, f / N)
            if planted: bt.plant(sk, p)
            frames.append(p)
        frames.append(bt.copy_pose(frames[0])); return frames
    new = []

    def look(p, t):
        s = math.tanh(2.4 * math.sin(TW * t)) / math.tanh(2.4); s2 = math.tanh(3.0 * math.sin(TW * 2 * t + 0.6)) / math.tanh(3.0)
        bt.look(sk, p, 75 * s, 12 * s2, -6 * abs(s))
        bt.rot(p, 'TailFan1', z=8 * math.sin(TW * 3 * t)); wings(p, 6 * max(0.0, math.sin(TW * 2 * t)) ** 4)
    new.append(('Idle_Look', 4.0, True, loop(4.0, STAND, look), []))

    def flap(p, t):
        e = bt.env(t, 0.0, 0.18, 0.80, 1.0); b = 0.5 + 0.5 * math.sin(TW * 5 * t)
        mix = [m + (u - m) * b for m, u in zip(MID or (0, 0, 0), UP or (0, 0, 0))]
        wing_pose(p, mix, e)
        bt.rot(p, 'Neck1', x=-16 * e); bt.rot(p, 'Head', x=8 * e); bt.rot(p, sk.mover, x=-14 * e)
        bt.rot(p, 'TailFan1', x=14 * e)
    N = bt.frames_of(1.4)
    if not FLYER: new.append(('Flap', 1.4, False, loop(1.4, STAND, flap)[:-1] + [bt.copy_pose(STAND)],
                                       [(round((k + 0.25) / 5 * N), 'WingFlap', '') for k in (1, 2, 3)]))

    voice = VOICE[NAME]
    if voice:
        def call(p, t):
            e = bt.env(t, 0.0, 0.18, 0.82, 1.0); w = 0.0
            if 0.2 < t < 0.8: w = max(0.0, math.sin(math.pi * 5 * (t - 0.2) / 0.6)) ** 0.7
            bt.rot(p, 'Neck1', x=-14 * e - 8 * w); bt.rot(p, 'Neck2', x=6 * e); bt.rot(p, 'Head', x=-10 * e - 8 * w, z=18 * e)
            bt.rot(p, 'Beak_Lower', x=26 * w); bt.rot(p, 'TailFan1', x=12 * w); wings(p, 8 * w)
        frames = loop(1.4, STAND, call)[:-1] + [bt.copy_pose(STAND)]
        new.append((voice[0], 1.4, False, frames, [(round(0.28 * bt.frames_of(1.4)), 'Vocal', voice[1])]))

    # squat: the body sinks until its lowest vertex nearly touches the ground, the legs fold under it
    SIT = bt.copy_pose(STAND)
    for _ in range(4):
        z = float(sk.skin(sk.fk(SIT), body_mask)[:, 2].min()); bt.lower_body(sk, SIT, z - 0.004); bt.plant(sk, SIT)
    if 'Neck1' in sk.idx:
        M = sk.fk(SIT); N0 = M['Neck1'].translation; H0 = M['Head'].translation
        down0 = bt.head_down_deg(sk, M)
        target = N0 + (H0 - N0) * 0.42                                      # the neck folds: head sinks towards the shoulders
        bt.neck_ik2(sk, SIT, target); bt.set_head_down(sk, SIT, down0 + 24)
    else:                                                               # chicks have no neck: the head just droops
        bt.rot(SIT, 'Head', x=24)
    bt.rot(SIT, 'Head', y=9, z=8)
    bt.rot(SIT, 'TailFan1', x=-8); wings(SIT, 3)

    # long tails must not go into the ground when squatting: tilt the tail fan the way that raises it
    tail = (sk.W[:, [sk.idx[b] for b in ('TailFan1', 'TailFan2', 'Tail') if b in sk.idx]].sum(1) > 0.5)
    low = lambda p: float(sk.skin(sk.fk(p), tail)[:, 2].min())
    for _ in range(40 if tail.any() else 0):
        if low(SIT) >= 0.004: break
        tries = []
        for sg in (3.0, -3.0):
            q = bt.copy_pose(SIT); bt.rot(q, 'TailFan1', x=sg); bt.rot(q, 'TailFan2', x=0.6 * sg); tries.append((low(q), sg, q))
        SIT = max(tries, key=lambda t: t[0])[2]
    other = ~tail
    if tail.any(): print('SLEEP lowest tail', round(low(SIT), 3), 'rest', round(float(sk.skin(sk.fk(SIT), other)[:, 2].min()), 3))

    def sleep(p, t):
        s = math.sin(TW * t); bt.rot(p, 'Neck1', x=2.5 * s); bt.rot(p, 'TailFan1', x=3 * s); wings(p, 4 * max(0.0, s))
    new.append(('Sleep', 4.0, True, loop(4.0, SIT, sleep), []))

    h = bt.copy_pose(STAND); bt.body(sk, h, (0.0, 0.07 * H, -0.12 * H), pitch=-16, roll=6)
    bt.rot(h, 'Neck1', x=-24); bt.rot(h, 'Head', x=14, z=20); bt.rot(h, 'Beak_Lower', x=20); wings(h, 30); bt.rot(h, 'TailFan1', x=26)
    new.append(('Hit_React', 0.6, False, keyed(0.6, [(0.0, STAND), (0.2, h), (0.5, h), (1.0, STAND)], lambda p, t: None), []))

    if 'Walk' in sp.get('gait', {}) and not FLYER:
        w = sp['gait']['Walk']; T = round(max(0.34, w['T'] * 0.55) * 30) / 30.0
        sp['gait']['Run'] = dict(w, T=T, duty=0.44, speed=round(w['speed'] * 2.6, 3), lift=w['lift'] * 1.6, toe_curl=34,
                                 pitch=w.get('pitch', 4.0) + 12, roll=1.5, sway=w.get('sway', 0.004) * 0.5)

        def run(p, ph):
            bt.rot(p, 'Neck1', x=6 + 3 * math.sin(TW * 2 * ph)); bt.rot(p, 'Head', x=-12 - 3 * math.sin(TW * 2 * ph))
            wings(p, 10 + 6 * math.sin(TW * 2 * ph))
            bt.rot(p, 'TailFan1', x=10 + 5 * math.sin(TW * 2 * ph - 1.0))
        fr, ev, extra = bt.gait(sk, sp, 'Run', run); extra['head_travel'] = 0.0
        new.append(('Run', T, True, fr, ev, extra))

    added = []
    for item in new:
        c, T, lp, frames, events = item[:5]
        if c in have: continue
        out[c] = dict(frames=frames, events=events, loop=lp, bones=None, extra=item[5] if len(item) > 5 else {})
        added.append((c, T, lp))
    return added


def anchor_wings(sk, rig, acts, clips):
    """the wing pivots sit outside the wing geometry, so a raised wing would leave a gap at the shoulder: key a bone
    offset in every clip that keeps the inner root of each wing where it is in the folded stance"""
    import numpy as np
    from bpy_extras import anim_utils
    stand = clips['Idle']['frames'][0]; S0 = sk.fk(stand)
    for side in ('L', 'R'):
        bone = 'WingUpper.' + side
        if bone not in sk.idx: bone = 'Wing.' + side
        if bone not in sk.idx: continue
        i = sk.idx[bone]; m = np.where(sk.W[:, i] > 0.5)[0]
        P0 = sk.skin(S0)[m]; sx = 1.0 if side == 'L' else -1.0
        head = np.array(S0[bone].translation)
        front = P0[:, 1] <= np.percentile(P0[:, 1], 60)                      # the shoulder end of the folded wing
        cand = m[front]; root = cand[np.argsort(np.abs(P0[front, 0]))[:max(4, len(cand) // 4)]]      # its inner side
        home = sk.skin(S0)[root].mean(0)
        for name, act in acts.items():
            frames = clips[name]['frames']; vals = []
            for p in frames:
                M = sk.fk(p); off = Vector((0.0, 0.0, 0.0))
                if name in ('Flap', 'Hit_React', 'Run'):
                    spread = min(1.0, sum(abs(a - b) for a, b in zip(p[bone][1], stand[bone][1])) / 0.6)
                    Mb = sk.fk(stand)                                     # where the root would be if the wing stayed folded
                    ref = (M['Body'] @ Mb['Body'].inverted()) @ Vector(home)
                    now = Vector(sk.skin(M)[root].mean(0))
                    delta = (ref - now) * spread
                    base = M[sk.parent[bone]] @ sk.rel[bone]
                    off = base.to_3x3().inverted() @ delta
                vals.append(off)
            cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0])
            for k in range(3):
                path = f'pose.bones["{bone}"].location'
                fc = cb.fcurves.find(path, index=k) or cb.fcurves.new(path, index=k, group_name=bone)
                while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[-1], fast=True)
                fc.keyframe_points.add(len(vals)); co = []
                for f, v in enumerate(vals): co += [float(f), v[k]]
                fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', [1] * len(vals)); fc.update()
    for pb in rig.pose.bones: pb.location = (0, 0, 0)


# head-down clips rejected in review: the neck folded so far that segments separated or the face sank into the chest
EASE = {'Goose': ('Graze', 0.62), 'Pigeon': ('Peck', 0.62), 'Chick': ('Peck', 0.34)}


def ease_neck(sk, C, stand, k):
    """the neck and head move only k of their authored swing; the body leans further instead to bring the beak down"""
    head = sk.mask(['Head', 'Beak_Lower']) if hasattr(sk, 'mask') else (sk.W[:, [sk.idx['Head'], sk.idx['Beak_Lower']]].sum(1) > 0.5)
    body = sk.W[:, sk.idx['Body']] > 0.5
    zmin = lambda p, m: float(sk.skin(sk.fk(p), m)[:, 2].min())
    low0 = zmin(stand, head)
    for p in C['frames']:
        want = zmin(p, head); depth = max(0.0, min(1.0, (low0 - want) / max(low0, 1e-3)))
        for n in ('Neck', 'Neck1', 'Neck2', 'Head'):
            if n in p: p[n][1] = [s + k * (v - s) for s, v in zip(stand[n][1], p[n][1])]
        if depth < 0.05: continue
        feet = None
        for _ in range(26):
            if zmin(p, head) <= want + 0.15 * (low0 - want) or zmin(p, body) < 0.004: break
            p[sk.mover][1][0] += math.radians(2.0); bt.plant(sk, p)
    C['frames'][-1] = bt.copy_pose(C['frames'][0])


def float_body(sk, C):
    body = sk.W[:, sk.idx['Body']] > 0.5
    zs = sk.skin(sk.fk(C['frames'][0]), body)[:, 2]; lo, hi = float(zs.min()), float(zs.max())
    line = lo + 0.34 * (hi - lo)                                            # a third of the body under water
    N = len(C['frames']) - 1
    for f, p in enumerate(C['frames']):
        t = f / N
        bt.lower_body(sk, p, line - 0.025 * (hi - lo) * math.sin(TW * 2 * t))
        bt.rot(p, sk.mover, y=2.5 * math.sin(TW * t), x=1.5 * math.sin(TW * 2 * t + 1.0))


def hook(module):
    build = module.build_clips

    def wrapped(sk, sp):
        own = list(sp['clips'])
        if FLYER: sp['fly']['leg'] = (38.0, 24.0, 34.0)                 # feet trail under the tail instead of through the back
        if NAME == 'Sparrow':                                           # flatter, wider beat
            F = sp['fly']; F.update(amp=38.0, mid=2.0, sweep=2.0, sweep_up=6.0, twist=4.0, lag=(0.0, 8.0), lag0=(0.0, 4.0), lsweep_up=(0.0, 4.0))
        out = build(sk, dict(sp, clips=own))
        if NAME in ('Duck', 'Duckling'): float_body(sk, out['Swim']); print('FLOAT Swim')
        if NAME in EASE:
            clip, k = EASE[NAME]; ease_neck(sk, out[clip], bt.copy_pose(out['Idle']['frames'][0]), k); print('EASED', clip)
        sp['clips'] = own + add_clips(sk, sp, out, own)
        lim = dict(sp['limits'])
        lim.update({'Body': dict(x=(-60, 60), y=(-25, 25), z=(-30, 30)), 'WingUpper': dict(x=(-40, 40), y=(-45, 45), z=(-105, 105)),
                    'WingLower': dict(x=(-40, 40), y=(-70, 70), z=(-70, 70))})
        sp['limits'] = lim
        return out
    module.build_clips = wrapped


module = rs.hc
hook(module)
importlib.reload = lambda m: m
export = CMD == 'export'
check = getattr(rs, 'CHECK', os.path.join(os.environ.get('TEMP', '/tmp'), 'FarmAnimals_check_' + low))
os.makedirs(check, exist_ok=True)
B = rs.rig_model(os.path.join(rs.ART, 'Textures') if export else os.path.join(check, 'tex'))
res = rs.anim(B)
clips, acts = (res[1], res[2]) if len(res) == 4 else (res[0], res[1])
rig = B['rig']; sc = B['sc']
if af.add_eye_bones(rig, B['obs']):
    af.eye_lids(rig, acts); print('EYELIDS')
SP = B['SP']
af.ground_action(sc, rig, list(B['obs'].values()), acts['Sleep'], bone='Body')      # the squatting bird rests on the ground
if not FLYER:
    anchor_wings(B['sk'], rig, acts, clips); print('WINGS anchored')
if CMD == 'strips':
    for key in ('Flap', 'Sleep', 'Run', 'Hit_React'):
        if key not in acts: continue
        act = acts[key]; N = int(act.frame_end); an.assign(rig, act)
        st = [(lambda f=round(i * N / 7): (sc.frame_set(f), bpy.context.view_layer.update())) for i in range(8)]
        rs.strip(B, st, os.path.join(check, f'rework_{key}.png'), (1.0, -0.5, 0.22))
    an.assign(rig, None); print('CHECK', check)
else:
    al = [acts[c] for c, _, _ in SP['clips']]
    bpy.data.objects.remove(B['tmp'], do_unlink=True)
    body = af._join(list(B['obs'].values()), rs.ASSET); parts = [body]
    fbx = os.path.join(rs.ART, 'Meshes', rs.ASSET + '.fbx')
    rs.export_nla(rig, parts, al, fbx)
    X = rs.reimport_check(fbx, rig, parts, al)
    rs.events_json(SP, clips, os.path.join(rs.ART, 'Meshes', rs.ASSET + '.events.json'))
    an.assign(rig, None)
    for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
    coll = B['coll']
    data = {coll} | set(coll.objects) | {o.data for o in coll.objects if o.data} | {B['mat'], B['img']} | set(al)
    bpy.data.libraries.write(os.path.join(rs.ART, 'Blend', rs.ASSET + '.blend'), data, fake_user=True, path_remap='ABSOLUTE')
    print('vertex error', max(v for v in X['max_vertex_error_m'].values() if v is not None), 'missing', X['missing_parts'])
    print('DONE', NAME, [a.name for a in al])
