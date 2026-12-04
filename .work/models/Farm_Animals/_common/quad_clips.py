# quad_clips.py - the full behaviour set for the hoofed / four-legged animals of the pack (skeleton Q and reduced
# variants): Idle_Look, Run, Lie_Down, Lie_Idle, Sleep, Stand_Up, a vocal clip and Hit_React, on top of the species'
# own Idle / Walk / Graze. Generators come from animal_anim.py (written for the cow); here the cow-specific body heights
# are replaced by the species table sp['quad']:
#   lie     dict(fa, fl, ff, hdir, hl, hf)  folded-leg angles of the lying pose (see lie_pose)
#   sleep   (Neck1 pitch, Neck2 pitch, Head pitch, yaw) added to the lying pose; jaw: mouth opening of the vocal clip
#   belly   bones whose lowest skinned vertex rests on the ground when lying
#   voice   (clip name, event string)
#   scale   size relative to the cow (offsets in metres are multiplied by it)
import math
from mathutils import Vector
import animal_anim as an
from animal_anim import *
from animal_anim import R, LEGS

TW = 2 * math.pi
FRONT = ['FrontUpper.L', 'FrontLower.L', 'FrontFoot.L', 'FrontUpper.R', 'FrontLower.R', 'FrontFoot.R']
HIND = ['HindUpper.L', 'HindLower.L', 'HindFoot.L', 'HindUpper.R', 'HindLower.R', 'HindFoot.R']


def set_dir(sk, p, bone, wd):
    """point a bone along the world direction wd (minimal rotation from its rest direction, parent pose as in p)"""
    M = sk.fk(p); M0 = M[sk.parent[bone]] @ sk.rel[bone]
    dl = M0.to_3x3().inverted() @ Vector(wd).normalized()
    e = Vector((0, 1, 0)).rotation_difference(dl).to_euler('XYZ'); p[bone][1] = [e.x, e.y, e.z]


def belly_down(sk, p, bones):
    m = sk.mask(bones)
    for _ in range(3):
        z = sk.minz(p, m)
        if abs(z) < 1e-5: break
        raise_body(sk, p, -z)


def lift_tail(sk, p):
    """long tails lie ON the ground: raise the tail chain until no tail vertex is below it"""
    bones = [b for b in ('Tail1', 'Tail2', 'Tail3') if b in sk.idx]
    m = sk.mask(bones)
    if not m.any(): return
    for _ in range(45):
        if sk.minz(p, m) >= -0.004: return
        for b, step in zip(bones, (2.0, 1.5, 1.5)):
            if p[b][1][0] < R(78): rot(p, b, x=step)


def lie_pose(sk, q):
    c = q['lie']; k = q['scale']
    p = new_pose(sk); body(sk, p, (0, 0.02 * k, -0.30 * k), roll=c.get('roll', 3.0))
    for s, sg in (('L', 1), ('R', -1)):
        if 'dirs' in c:                       # sphinx forelegs given as world angles below the forward horizontal
            for bone, ang in zip(('FrontUpper.', 'FrontLower.', 'FrontFoot.'), c['dirs']):
                set_dir(sk, p, bone + s, (0.04 * sg if bone == 'FrontUpper.' else 0.0, -math.cos(R(ang)), -math.sin(R(ang))))
        else:
            rot(p, 'FrontUpper.' + s, x=-c['fa']); rot(p, 'FrontLower.' + s, x=c['fl']); rot(p, 'FrontFoot.' + s, x=c['ff'])
        d = Vector(c['hdir']); d.x *= sg; set_dir(sk, p, 'HindUpper.' + s, d)
        rot(p, 'HindLower.' + s, x=-c['hl']); rot(p, 'HindFoot.' + s, x=c['hf'])
    for b, ang in c.get('neck', {}).items(): rot(p, b, x=ang)
    rot(p, 'Tail1', x=14); rot(p, 'Tail2', x=-8, z=12)
    belly_down(sk, p, q['belly'])
    lift_tail(sk, p)
    return p


def kneel_pose(sk, q):
    """front knees down, hind still standing"""
    k = q['scale']; p = new_pose(sk)
    body(sk, p, (0, 0.02 * k, -0.02 * k), pitch=q.get('kneel_pitch', 15.0))
    for s in ('L', 'R'):
        rot(p, 'FrontUpper.' + s, x=-6); rot(p, 'FrontLower.' + s, x=140); rot(p, 'FrontFoot.' + s, x=40)
    rot(p, 'Neck1', x=-12); rot(p, 'Head', x=-6)
    plant(sk, p, ['HindL', 'HindR'])
    m = sk.mask(FRONT + ['Spine2', 'Neck1'])
    for _ in range(5):
        z = sk.minz(p, m); raise_body(sk, p, -z); plant(sk, p, ['HindL', 'HindR'])
    return p


def grounded(sk, frames):
    """transitions: set pelvis height and pitch of every frame so that the lowest point of the front half and of the hind
    half both rest on the ground, then smooth the two curves (ends kept)"""
    import numpy as np
    fm = sk.mask(FRONT + ['Spine2']); hm = sk.mask(HIND + ['Pelvis'])
    span = abs(sk.rest['HindUpper.L'].translation.y - sk.rest['FrontUpper.L'].translation.y)
    dz = []; dp = []
    for p in frames:
        z0 = body_off(sk, p).z; a0 = p['Pelvis'][1][0]
        for _ in range(8):
            zf, zh = sk.minz(p, fm), sk.minz(p, hm)
            if abs(zf) < 1e-3 and abs(zh) < 1e-3: break
            p['Pelvis'][1][0] += 0.7 * (zf - zh) / span          # front higher than hind -> nose down
            raise_body(sk, p, -0.5 * (zf + zh) if abs(zf - zh) < 0.02 else -min(zf, zh))
        dz.append(body_off(sk, p).z - z0); dp.append(p['Pelvis'][1][0] - a0)
    for series, apply in ((np.array(dz), lambda p, v: raise_body(sk, p, v)),
                          (np.array(dp), lambda p, v: p['Pelvis'][1].__setitem__(0, p['Pelvis'][1][0] + v))):
        sm = series.copy()
        for _ in range(3): sm[1:-1] = (sm[:-2] + 2 * sm[1:-1] + sm[2:]) / 4
        for p, a, b in zip(frames, series, sm): apply(p, float(b - a))
    head = sk.mask(['Head', 'Jaw', 'Beard'])
    for p in frames:                                          # the muzzle and tail never dip under the ground
        lift_tail(sk, p)
        for _ in range(40):
            if sk.minz(p, head) >= -0.002: break
            rot(p, 'Neck1', x=-1.5)
    return frames


def build(sk, sp, gait_fn):
    """-> {clip: dict(frames, events[, extra])}; gait_fn(sk, sp, name, overlay) is the species' gait generator"""
    q = sp['quad']; k = q['scale']; dur = {c: (T, loop) for c, T, loop in sp['clips']}; out = {}
    STAND = stand_pose(sk)

    def loop_static(name, base, overlay, planted=LEGS):
        N = frames_of(dur[name][0]); fr = []
        for f in range(N):
            p = copy_pose(base); overlay(p, f / N); plant(sk, p, planted); fr.append(p)
        fr.append(copy_pose(fr[0])); return fr

    def ov_look(p, t):
        breathe(sk, p, t, 0.0, 2, 1.4)
        s = math.tanh(2.2 * math.sin(TW * t)) / math.tanh(2.2); A = q.get('look', 55.0) * s                  # long single-mesh necks open a gap beyond ~35 deg
        rot(p, 'Neck1', z=-0.3 * A); rot(p, 'Neck2', z=-0.3 * A); rot(p, 'Head', z=-0.4 * A, x=-6 * abs(s))
        s2 = math.tanh(2.2 * math.sin(TW * (t - 0.04))) / math.tanh(2.2)
        rot(p, 'Ear.L', z=-18 * s2, x=4); rot(p, 'Ear.R', z=-18 * s2, x=4)
        tail_sway(p, t, (5, 8, 10), cycles=2)
    out['Idle_Look'] = dict(frames=loop_static('Idle_Look', STAND, ov_look), events=[])

    g = sp['gait']['Run']

    def ov_run(p, ph):
        # bounding gallop: hind pair, then front pair; the body leaves the ground after the front pair and rocks nose-down
        # onto it, nose-up off the hind pair
        d = g['duty']; start = g['phases']['FrontR'] + d; air = 1.0 - start
        if air > 0 and ph > start: raise_body(sk, p, g.get('hop', 0.0) * math.sin(math.pi * (ph - start) / air))
        rot(p, 'Pelvis', x=g.get('rock', 0.0) * math.sin(TW * (ph - 0.30)))
        rot(p, 'Spine1', x=-0.5 * g.get('rock', 0.0) * math.sin(TW * (ph - 0.10)))
        nod = g['nod'] * math.sin(TW * 2 * ph - 1.2)
        rot(p, 'Neck1', x=14 + 0.6 * nod); rot(p, 'Head', x=-10 - 0.3 * nod)      # neck stretched forward
        rot(p, 'Spine1', x=g.get('wool', 0) * math.sin(TW * 2 * ph - 2.0)); rot(p, 'Spine2', x=-g.get('wool', 0) * math.sin(TW * 2 * ph - 2.6))
        rot(p, 'Tail1', x=24 + 6 * math.sin(TW * 2 * ph - 1.5), z=g['tail'][0] * math.sin(TW * ph - 0.4))
        rot(p, 'Tail2', z=g['tail'][1] * math.sin(TW * ph - 0.9))
        ear(p, up=g['ear'] * math.sin(TW * 2 * ph - 2.0), back=18.0 + 0.5 * g['ear'] * math.sin(TW * 2 * ph - 2.6))
    fr, ev, extra = gait_fn(sk, sp, 'Run', ov_run)
    out['Run'] = dict(frames=fr, events=ev, extra=extra)

    slack, sk.straight = getattr(sk, 'straight', 0.0), 0.0          # transitions and impacts use the exact IK
    own_lie = q.get('lie_frame')                                  # a species with an accepted Lie_Idle keeps it
    LIE = copy_pose(own_lie) if own_lie else lie_pose(sk, q); off = tuple(body_off(sk, LIE))
    KNEEL = blend(STAND, LIE, 0.5) if q.get('sphinx') else kneel_pose(sk, q)     # dogs and cats do not kneel
    k1 = copy_pose(STAND); rot(k1, 'Neck1', x=18); body(sk, k1, (0, 0.04 * k, -0.02 * k)); plant(sk, k1)
    k3 = copy_pose(LIE); body(sk, k3, (off[0], off[1], off[2] + 0.07 * k), pitch=7.0, roll=1.0)
    Nd = frames_of(dur['Lie_Down'][0])
    out['Lie_Down'] = dict(frames=grounded(sk, keyed(sk, Nd, [(0.0, STAND, LEGS), (0.18, k1, LEGS), (0.50, KNEEL, ['HindL', 'HindR']),
                                                             (0.80, k3, []), (1.0, LIE, [])], lift=False)), events=[])

    def ov_lie(p, t):
        breathe(sk, p, t, 0.0, 2, 2.0); chew(p, t, 6, 12, 7); ear(p, up=-5 + 14 * bump(t, 0.4, 0.06), back=4 + 10 * bump(t, 0.75, 0.05))
        rot(p, 'Neck1', x=2.0 * math.sin(TW * t)); rot(p, 'Head', z=5 * math.sin(TW * t + 0.7)); tail_sway(p, t, (0, 6, 8))
        belly_down(sk, p, q['belly']); lift_tail(sk, p)
    if not own_lie: out['Lie_Idle'] = dict(frames=loop_static('Lie_Idle', LIE, ov_lie, planted=[]), events=[])

    sl = copy_pose(LIE); n1, n2, hd, yaw = q['sleep']      # neck down and forward, face turned up again, a little to the side
    rot(sl, 'Neck1', x=n1, z=yaw); rot(sl, 'Neck2', x=n2, z=0.8 * yaw); rot(sl, 'Head', x=hd, z=0.5 * yaw); ear(sl, up=8, back=40)

    def ov_sleep(p, t):
        breathe(sk, p, t, 0.0, 1, 3.0); rot(p, 'Head', x=-2.5 * math.sin(TW * t)); rot(p, 'Neck1', x=1.5 * math.sin(TW * t)); belly_down(sk, p, q['belly']); lift_tail(sk, p)
    out['Sleep'] = dict(frames=loop_static('Sleep', sl, ov_sleep, planted=[]), events=[])

    s1 = copy_pose(LIE); rot(s1, 'Neck1', x=24); body(sk, s1, (off[0], off[1] - 0.03 * k, off[2]), pitch=3.0)
    s3 = copy_pose(STAND); rot(s3, 'Neck1', x=-6); rot(s3, 'Head', x=-4); plant(sk, s3)
    Nu = frames_of(dur['Stand_Up'][0])
    out['Stand_Up'] = dict(frames=grounded(sk, keyed(sk, Nu, [(0.0, LIE, []), (0.18, s1, []), (0.55, KNEEL, ['HindL', 'HindR']),
                                                             (0.85, s3, LEGS), (1.0, STAND, LEGS)], lift=False)), events=[])

    sk.straight = 0.0
    h1 = copy_pose(STAND); body(sk, h1, (0.025 * k, 0.045 * k, -0.06 * k), pitch=-1.0, roll=1.0, yaw=3.0)
    rot(h1, 'Spine2', x=-4); rot(h1, 'Neck1', x=-14); rot(h1, 'Neck2', x=-10); rot(h1, 'Head', x=-14, z=8); ear(h1, up=18, back=42)
    rot(h1, 'Tail1', x=38); rot(h1, 'Tail2', x=15); plant(sk, h1)
    if q.get('hit', 1.0) != 1.0: h1 = blend(STAND, h1, q['hit']); plant(sk, h1)      # big heads on thin necks flinch less
    h2 = blend(STAND, h1, -0.25); plant(sk, h2)
    out['Hit_React'] = dict(frames=keyed(sk, frames_of(dur['Hit_React'][0]),
                                         [(0.0, STAND, LEGS), (0.17, h1, LEGS), (0.45, h2, LEGS), (1.0, STAND, LEGS)]), events=[])

    sk.straight = slack
    name, word = q['voice']
    m1 = copy_pose(STAND); rot(m1, 'Neck1', x=8); rot(m1, 'Neck2', x=-10); rot(m1, 'Head', x=-14, z=14); ear(m1, up=-8, back=20)
    jw = q.get('jaw', 22)
    m2 = copy_pose(m1); m3 = copy_pose(m1)
    Nv = frames_of(dur[name][0])

    def ov_voice(p, t):
        if 0.22 < t < 0.82:
            w = max(0.0, math.sin(math.pi * 6 * (t - 0.22) / 0.60)) ** 0.6            # three calls with the mouth shut between
            rot(p, 'Jaw', x=jw * w); rot(p, 'Head', x=-11 * w); rot(p, 'Neck2', x=-5 * w); rot(p, 'Spine2', x=-2.5 * w)
            ear(p, up=10 * w, back=6 * w); rot(p, 'Tail1', z=14 * w)
    out[name] = dict(frames=keyed(sk, Nv, [(0.0, STAND, LEGS), (0.20, m1, LEGS), (0.30, m2, LEGS), (0.74, m3, LEGS), (0.84, m1, LEGS),
                                           (1.0, STAND, LEGS)], ov_voice), events=[(round(0.28 * Nv), 'Vocal', word)])
    for c in out:
        T, loop = dur[c]; out[c]['loop'] = loop; out[c].setdefault('bones', None); out[c].setdefault('extra', {})
    return out


def gait_overlay(sk, sp, name, overlay):
    """animal_anim.gait with the secondary motion supplied by the caller: overlay(pose, phase) runs before the leg IK"""
    import numpy as np
    import animal_rig as ar
    g = sp['gait'][name]; T = g['T']; N = frames_of(T); duty = g['duty']; v = g['speed']; S = duty * v * T
    targ = []; need = {'Front': np.zeros(N), 'Hind': np.zeros(N)}; stance = {k: [] for k in LEGS}
    piv = {k: sk.rest[ar.LEGS[k][0]].translation.copy() for k in LEGS}
    for f in range(N):
        ph = f / N; row = {}
        for k in LEGS:
            p = (ph - g['phases'][k]) % 1.0; G = sk.feet[k]; L3 = sk.length[ar.LEGS[k][2]]
            fl = g['flick'][0 if k.startswith('Front') else 1]
            if p < duty:
                y = G.y - S / 2 + S * p / duty; z = 0.0; hp = 0.0; stance[k].append(f)
            else:
                s = (p - duty) / (1 - duty)
                y = G.y + S / 2 - S * (s - math.sin(TW * s) / TW)
                z = g['lift'] * math.sin(math.pi * s) ** 1.3; hp = R(fl) * math.sin(math.pi * s) ** 2
            row[k] = (Vector((G.x, y, z + L3)), hp)
            if p < duty:
                up, lo, ft, front = ar.LEGS[k]; Lm = (1.0 if front else 0.985) * (sk.length[up] + sk.length[lo])
                dy = y - piv[k].y; vert = math.sqrt(max(Lm * Lm - dy * dy, 0.0))
                gk = 'Front' if front else 'Hind'
                need[gk][f] = max(need[gk][f], (piv[k].z - (z + L3)) - vert)
        targ.append(row)
    drops = {}
    for gk, a in need.items():
        Fc = np.fft.rfft(a); Fc[4:] = 0; sm = np.fft.irfft(Fc, N)
        sm += max(0.0, float((a - sm).max())); drops[gk] = sm + g['crouch']
        if gk == 'Front': drops[gk] = np.full(N, 0.5 * float(a.max()))   # straight forelegs
    span = piv['HindL'].y - piv['FrontL'].y
    frames = []
    for f in range(N):
        pose = new_pose(sk); df, dh = drops['Front'][f], drops['Hind'][f]
        body(sk, pose, (0, 0, -dh), pitch=math.degrees(math.asin(max(-1.0, min(1.0, (df - dh) / span)))),
             roll=g.get('roll', 0.0) * math.sin(TW * f / N))
        overlay(pose, f / N)
        for k in LEGS: an.leg_ik(sk, pose, k, *targ[f][k])       # module attribute: goats replace the IK (bent hocks)
        frames.append(pose)
    frames.append(copy_pose(frames[0]))
    events = sorted([(round(g['phases'][k] * N) % N, 'Footstep', k) for k in LEGS])
    return frames, events, dict(stance=stance, speed=v, step=S, N=N)


def sleep_head(sk, q, lie):
    """sleeping head of a dog / cat / fox: chin just above the ground, head in FRONT of the chest (not buried in it),
    muzzle pointing slightly down -> (neck1, neck2, head, yaw)"""
    import numpy as np
    head = sk.mask(['Head', 'Jaw']); chest = sk.mask(['Spine2']); k = q['scale']
    front = float(np.percentile(sk.skin(sk.fk(lie), chest)[:, 1], 5))
    best = None
    for n1 in range(-10, 66, 5):
        for n2 in (-10, 0, 10, 20, 30):
            for hd in range(-50, 41, 10):
                p = copy_pose(lie); rot(p, 'Neck1', x=n1, z=-10); rot(p, 'Neck2', x=n2, z=-8); rot(p, 'Head', x=hd, z=-5)
                M = sk.fk(p); P = sk.skin(M, head); chin = float(P[:, 2].min()); cy = float(P[:, 1].mean())
                a = M['Head'].to_3x3().col[1]; down = math.degrees(math.atan2(-a.z, -a.y))
                cost = (abs(chin - 0.03 * k) / k + 3.0 * max(0.0, cy - (front - 0.10 * k)) / k + abs(down - 25) / 400
                        + (abs(n1) + abs(n2) + abs(hd)) / 3000)
                if best is None or cost < best[0]: best = (cost, n1, n2, hd, chin, down)
    print('SLEEP head', best[1:4], 'chin', round(best[4], 3), 'muzzle down', round(best[5]))
    return (best[1], best[2], best[3], -10)


def tune(sk, q):
    """pick the folded-leg and sleeping-head angles of a species by search: legs rest just above the ground with the
    belly down, the chin of the sleeping head nearly touches it. Results still need a visual check."""
    front = sk.mask(FRONT); hind = sk.mask(HIND); head = sk.mask(['Head', 'Jaw', 'Beard'])
    ff_ = sk.mask(['FrontFoot.L', 'FrontFoot.R']); hf_ = sk.mask(['HindFoot.L', 'HindFoot.R'])

    def zs(c):
        q['lie'] = c; M = sk.fk(lie_pose(sk, q))
        return tuple(float(sk.skin(M, m)[:, 2].min()) for m in (front, hind, ff_, hf_))
    base = dict(fa=58, fl=150, ff=5, hdir=(0.12, -0.8, -0.35), hl=20, hf=0, neck={'Neck1': 6, 'Neck2': -6, 'Head': -2})
    cost = lambda z: abs(z - 0.006) * (4.0 if z < 0 else 1.0)
    def fc(c, i):                      # leg rests on the ground and so does its hoof
        z = zs(c); return cost(z[i]) + 0.6 * abs(z[i + 2] - 0.012)
    if q.get('sphinx'):
        best = min(((fc(dict(base, dirs=(a, l, f)), 0) + 0.00004 * (abs(l) + abs(f - 15)), a, l, f)
                    for a in range(-40, 81, 5) for l in (-12, -6, 0, 6, 12) for f in (0, 15, 30, 50)))
        base['dirs'] = best[1:]
    else:
        best = min(((fc(dict(base, fa=a, fl=l, ff=f), 0) + 0.0002 * abs(l - (0 if q.get('sphinx') else 150)) + 0.0001 * abs(a - 58), a, l, f)
                    for a in range(35, 76, 5) for l in (range(0, 25, 6) if q.get('sphinx') else range(110, 166, 8))
                    for f in ((-55, -35, -15, 5) if q.get('sphinx') else (-20, 0, 20))))
        base.update(fa=best[1], fl=best[2], ff=best[3])
    best = min(((fc(dict(base, hdir=(0.12, -0.8, hz), hl=l, hf=f), 1) + 0.0001 * abs(l - 20), hz, l, f)
                for hz in (-0.1, -0.25, -0.35, -0.55, -0.8) for l in (0, 15, 30, 50, 70) for f in (-30, 0, 30)))
    base.update(hdir=(0.12, -0.8, best[1]), hl=best[2], hf=best[3])
    q['lie'] = base; z = zs(base)
    LIE = lie_pose(sk, q); found = []
    for n1 in range(12, 71, 4):
        p = copy_pose(LIE); n2 = 10; hd = max(-46, 16 - n1 - n2)
        rot(p, 'Neck1', x=n1, z=-6); rot(p, 'Neck2', x=n2, z=-5); rot(p, 'Head', x=hd, z=-3)
        hz = float(sk.skin(sk.fk(p), head)[:, 2].min()); found.append((abs(hz - 0.025), n1, n2, hd, hz))
    s = min(found); q['sleep'] = (s[1], s[2], s[3], -6)
    print('TUNE lie', base, 'front z', round(z[0], 3), 'hind z', round(z[1], 3), 'hooves', round(z[2], 3), round(z[3], 3), '| sleep', q['sleep'], 'chin z', round(s[4], 3))
