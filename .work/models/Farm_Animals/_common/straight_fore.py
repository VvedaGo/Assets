# straight_fore.py - post-process for finished gait clips: a weight-bearing foreleg is a straight column (it folds only in
# the swing). The shoulders move up by the mean shortfall of the stance legs, every foot keeps its original target and
# hoof direction, hind legs are re-solved. Everything else of the clip stays as authored.
import math
import numpy as np
from mathutils import Vector
import animal_anim as an
from animal_anim import LEGS, copy_pose
import animal_rig as ar

GAITS = ('Walk', 'Trot', 'Run')
SINK = 0.04                   # deepest a straight paw may sink, share of the leg length


def _weights(stance, N, ramp=3):
    w = np.zeros(N)
    if not stance: return w
    for f in range(N):
        d = min(min((f - s) % N, (s - f) % N) for s in stance)
        w[f] = max(0.0, 1.0 - d / ramp)
    return w


def straighten(sk, C):
    ex = C.get('extra') or {}
    if 'stance' not in ex: return False
    frames = C['frames'][:-1]; N = len(frames)
    front = [k for k in LEGS if ar.LEGS[k][3]]
    w = {k: _weights(ex['stance'][k], N) for k in front}
    span = abs(sk.rest['HindUpper.L'].translation.y - sk.rest['FrontUpper.L'].translation.y)
    saved = (getattr(sk, 'straight', 0.0), getattr(sk, 'straight_front', 0.0)); sk.straight = sk.straight_front = 0.0
    keep = []; need = np.zeros(N)
    for f, p in enumerate(frames):
        M = sk.fk(p); row = {}
        for k in LEGS:
            up, lo, ft, _ = ar.LEGS[k]
            row[k] = (M[ft].translation.copy(), M[ft].to_3x3().col[1].copy())
        keep.append(row)
        s = []; n = 0.0
        for k in front:
            up, lo, ft, _ = ar.LEGS[k]; hip = (M[sk.parent[up]] @ sk.rel[up]).translation
            L = (sk.rest[ft].translation - sk.rest[up].translation).length
            s.append(w[k][f] * (L - (row[k][0] - hip).length)); n += w[k][f]
        need[f] = sum(s) / n if n else 0.0
    for _ in range(4): need = (np.roll(need, 1) + 2 * need + np.roll(need, -1)) / 4
    out = []
    for f, p0 in enumerate(frames):
        p = copy_pose(p0); p['Pelvis'][1][0] -= math.asin(max(-0.3, min(0.3, float(need[f]) / span)))
        for k in LEGS:
            up, lo, ft, is_front = ar.LEGS[k]; F, D = keep[f][k]
            an.leg_ik(sk, p, k, F, 0.0)
            if is_front and w[k][f] > 0:
                M = sk.fk(p); M0 = M[sk.parent[up]] @ sk.rel[up]
                t = M0.inverted() @ F; beta = math.atan2(-t.x, t.y)
                # straight leg (rest shape of the lower bone) aimed at the foot target
                end = sk.rel[lo] @ sk.rel[ft].translation                    # fetlock in the upper-bone frame, rest shape
                base = math.atan2(end.z, end.y)
                a1 = math.atan2(t.z, math.hypot(t.x, t.y)) - base
                u = float(w[k][f])
                L = end.length; short = L - t.length                       # never sink the paw deeper than 4 % of the leg
                if short > SINK * L: u *= SINK * L / short
                p[up][1][0] += u * (a1 - p[up][1][0]); p[up][1][2] += u * (beta - p[up][1][2]); p[lo][1][0] *= (1 - u)
            M = sk.fk(p); M0 = M[lo] @ sk.rel[ft]
            d = M0.to_3x3().inverted() @ D
            p[ft][1] = [math.atan2(d.z, d.y), p0[ft][1][1], p0[ft][1][2]]
        out.append(p)
    out.append(copy_pose(out[0]))
    C['frames'] = out
    sk.straight, sk.straight_front = saved
    return True


def straighten_standing(sk, C):
    """standing clips that lower the head (grazing, drinking, calling): both forelegs stay straight columns and the neck,
    not the legs, keeps the muzzle at its authored height"""
    head = sk.mask(['Head', 'Jaw'])
    low = [float(sk.skin(sk.fk(p), head)[:, 2].min()) for p in C['frames']]
    N = len(C['frames']) - 1
    keep = C.get('extra')
    C['extra'] = {'stance': {k: list(range(N)) for k in LEGS}}
    straighten(sk, C)
    C['extra'] = keep or {}
    p0 = C['frames'][0]
    if low[0] < 0.6 * sk.rest['FrontUpper.L'].translation.z:                      # a head-down clip: re-aim neck and head
        hoof = min(sk.feet['FrontL'].y, sk.feet['FrontR'].y)                     # forward is -Y
        best = None
        for n1 in range(-70, 71, 5):
            for n2 in range(-30, 41, 10):
                for hd in range(-60, 41, 10):
                    q = copy_pose(p0); an.rot(q, 'Neck1', x=n1); an.rot(q, 'Neck2', x=n2); an.rot(q, 'Head', x=hd)
                    M = sk.fk(q); P = sk.skin(M, head); z = float(P[:, 2].min())
                    a_ = M['Head'].to_3x3().col[1]; down = math.degrees(math.atan2(-a_.z, -a_.y))
                    behind = max(0.0, float(P[:, 1].mean()) - (hoof - 0.12 * sk.rest['FrontUpper.L'].translation.z))
                    cost = abs(z - low[0]) * 3 + behind * 3 + abs(down - 62) / 150 + (abs(n1) + abs(n2) + abs(hd)) / 2500
                    if best is None or cost < best[0]: best = (cost, n1, n2, hd, z, down)
        print('HEAD DOWN', best[1:4], 'muzzle', round(best[4], 3), 'wanted', round(low[0], 3), 'angle', round(best[5]))
        for p in C['frames']:
            an.rot(p, 'Neck1', x=best[1]); an.rot(p, 'Neck2', x=best[2]); an.rot(p, 'Head', x=best[3])
        for p, z in zip(C['frames'], low):
            for _ in range(20):
                if float(sk.skin(sk.fk(p), head)[:, 2].min()) >= -0.003: break
                an.rot(p, 'Neck1', x=-1.0)
    C['frames'][-1] = copy_pose(C['frames'][0])


def hook(module, standing=()):
    """wrap module.build_clips so that its Walk / Trot / Run come out with straight weight-bearing forelegs"""
    build = module.build_clips

    def wrapped(sk, sp, *extra):
        out = build(sk, sp, *extra)
        for name in GAITS:
            if name in out and straighten(sk, out[name]): print('STRAIGHT forelegs', name)
        for name in standing:
            if name in out: straighten_standing(sk, out[name]); print('STRAIGHT standing', name)
        return out
    module.build_clips = wrapped
