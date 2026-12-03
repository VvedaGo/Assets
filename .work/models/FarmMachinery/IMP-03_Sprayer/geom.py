# geom.py - base geometry of IMP-03, split out of the 2026-11-24 build.py (Э7). Imported by build.py; design
# numbers and part functions only. Unity coordinates.
import math, bmesh, bpy
from mathutils import Vector, Matrix
from fm_common import *

# ---------------- design numbers (Unity coordinates, metres; root on the ground at the bbox centre) ----------------
HITCH_F = (0.55, 2.80)                           # Hitch_Front = drawbar eye centre (y, z), spec
PTO_F = (0.70, 2.95)                             # PTO_Front = Hitch_Front + (0, 0.15, 0.15) (CATALOG item 6)
REAR_END = -2.911                                # rear boom carrier = -(eye front 2.92): root stays at the bbox centre
WHEEL = dict(d=1.30, w=0.40, x=1.05, y=0.65, z=-0.50, lugs=16, lug_h=0.10)
TANK = dict(y=1.90, z0=-1.95, z1=1.45, r=0.80)   # 16-segment cylinder (apothem r); reference: longer and slimmer than spec 1.8 x 3.0
BOOM_PIV = (1.10, 1.90, -2.60)                   # Boom hinge (|x|, y, z), axis Y; rest = folded forward (Transport)
BOOM_X, BOOM_Y0, BOOM_Y1 = 1.20, 1.65, 2.15      # truss plane X, bottom / top rail centres
BOOM_TIP = 1.45                                  # rail tips (reference: just ahead of the tank front)



# ---------------- shared pack wheel (same function as IMP-01 build.py; lug_h optional, default 8 % of D) ----------------
def wheel(P, centre, d, w, lugs, outer=-1, n=16, lug_h=None):
    """tyre n segments near-black (slot 10) with `lugs` blocky lugs standing proud by lug_h (default 8 % of D), cream
    dished rim (3) with dark-cream inner face (4) and a 10-segment hub. Spin axis X; outer face at centre.x + outer*w/2.
    Lowest lug face is centred at the bottom, so the wheel rests on y = centre.y - d / 2."""
    c = Vector(centre); R = d / 2; h = w / 2; o = outer; Rc = R - (0.08 * d if lug_h is None else lug_h)
    def ring(x, r):
        rc = r / math.cos(math.pi / n)
        return [c + V(x, rc * math.cos(math.pi / n + 2 * math.pi * k / n), rc * math.sin(math.pi / n + 2 * math.pi * k / n)) for k in range(n)]
    prof = [(o * 0.20 * h, 0.50 * R), (o * 0.90 * h, 0.60 * R), (o * h, 0.773 * R), (o * 0.85 * h, Rc),
            (-o * 0.85 * h, Rc), (-o * h, 0.773 * R), (-o * 0.90 * h, 0.60 * R), (-o * 0.30 * h, 0.50 * R)]
    band = (CREAM, TYRE, TYRE, TYRE, TYRE, TYRE, CREAM_D)
    P.loft('tyre', [ring(x, r) for x, r in prof], lambda j, k: band[j], CREAM, CREAM_D)
    sweep(P, 'hub', c + V(0, 0, 0), c + V(o * (0.20 * h + 0.04), 0, 0), ngon(0.22 * R, 10, math.pi / 10),
          [(0, 1, 0), (1, 1, 0)], CREAM_D, CREAM_D, CREAM, ref=(0, 1, 0))
    tw = 0.125 * R
    for k in range(lugs):
        a = math.pi + 2 * math.pi * k / lugs
        u = V(0, math.cos(a), math.sin(a))
        x0, x1 = ((-0.98 * h, 0.50 * h) if k % 2 == 0 else (-0.50 * h, 0.98 * h))
        sweep(P, f'lug{k}', c + V(x0, 0, 0), c + V(x1, 0, 0), [(0.75 * R, -tw), (R, -tw), (R, tw), (0.75 * R, tw)],
              [(0, 1, 0), (1, 1, 0)], TYRE, TYRE, TYRE, ref=tuple(u))


# ---------------- helpers ----------------
def tbox(P, n, x0, x1, y0, y1, z0, z1, c=0.0, top=RED, side=RED_D, bot=RED_D, cham=None):
    """axis-aligned box, optional 45 deg chamfer on all four top edges; side may be callable(k): k 0 back(-z) 1 +x 2 front 3 -x"""
    def R(y, d): return [V(x0 + d, y, z0 + d), V(x1 - d, y, z0 + d), V(x1 - d, y, z1 - d), V(x0 + d, y, z1 - d)]
    rings = [R(y0, 0), R(y1 - c, 0), R(y1, c)] if c > 0 else [R(y0, 0), R(y1, 0)]
    ch = top if cham is None else cham
    P.loft(n, rings, lambda j, k: (side(k) if callable(side) else side) if j == 0 else ch, bot, top)


def rod(P, n, p0, p1, r, slot, cap, seg=8):
    a = Vector(p1) - Vector(p0)
    ref = (0, 1, 0) if abs(a.normalized().y) < 0.9 else (1, 0, 0)
    sweep(P, n, Vector(p0), Vector(p1), ngon(r, seg, math.pi / seg), [(0, 1, 0), (1, 1, 0)], slot, cap, cap, ref=ref)


def arch(P, n, cz, cy, r, th, xa, xb, angles):
    """mudguard: chamfered plate swept over a wheel (centre z, y), inner radius r, thickness th, across X xa..xb"""
    pts = [V(0, cy + r * math.sin(math.radians(t)), cz + r * math.cos(math.radians(t))) for t in angles]
    s = 1 if xb > xa else -1
    sec = [(0, xa), (0, xb), (-th + 0.03, xb), (-th, xb - s * 0.03), (-th, xa)]
    sl = {0: RED_D, 1: RED_D, 2: RED, 3: RED, 4: RED_D}
    path_sweep(P, n, pts, (1, 0, 0), sec, lambda j, k: sl[k], RED_D)




def plate_x(P, cname, x0, x1, cy, cz, wy, wz, ch, hole_r, s_face, s_side, s_bore, hn=8):
    """plate / block with flat faces normal to X, chamfered (y, z) outline and a through pin hole along X (IMP-01)"""
    bm = P.bm
    out = [(cy + a, cz + b) for a, b in chamf_rect(wy, wz, ch)]
    hole = [(cy + hole_r * math.cos(math.pi / hn + 2 * math.pi * i / hn), cz + hole_r * math.sin(math.pi / hn + 2 * math.pi * i / hn)) for i in range(hn)]
    o0 = [bm.verts.new((x0, y, z)) for y, z in out]; o1 = [bm.verts.new((x1, y, z)) for y, z in out]
    h0 = [bm.verts.new((x0, y, z)) for y, z in hole]; h1 = [bm.verts.new((x1, y, z)) for y, z in hole]
    faces = fill(P, [o0, h0], s_face, (1, 0, 0)) + fill(P, [o1, h1], s_face, (1, 0, 0))
    faces += tube(P, o0, o1, s_side) + tube(P, h0, h1, s_bore)
    P.comp.append((cname, faces, False))


def plate_y(P, n, y0, y1, outline, holes, s_face, s_side, s_hole):
    """horizontal plate between y0 and y1 from an (x, z) outline with optional (x, z) hole loops"""
    bm = P.bm
    o0 = [bm.verts.new((x, y0, z)) for x, z in outline]; o1 = [bm.verts.new((x, y1, z)) for x, z in outline]
    h0 = [[bm.verts.new((x, y0, z)) for x, z in h] for h in holes]; h1 = [[bm.verts.new((x, y1, z)) for x, z in h] for h in holes]
    faces = fill(P, [o0] + h0, s_face, (0, 1, 0)) + fill(P, [o1] + h1, s_face, (0, 1, 0)) + tube(P, o0, o1, s_side)
    for a, b in zip(h0, h1): faces += tube(P, a, b, s_hole)
    P.comp.append((n, faces, False))


def prism_x(P, n, x0, x1, zy, side, cap0, cap1):
    """prism along X of a closed (z, y) polygon; side(k) per polygon edge"""
    P.loft(n, [[V(x0, y, z) for z, y in zy], [V(x1, y, z) for z, y in zy]], lambda j, k: side(k) if callable(side) else side, cap0, cap1)


def linkage_frame(P, pin_z, top_y, top_z, pin_y=0.60, lug_x=0.45, cross_y=None):
    """shared three-point linkage frame (IMP-01 pattern): two lower lugs 0.14 (Z) x 0.22 (Y) x 0.08 (X) with 8-segment
    pin holes Ø0.07 on the pin axis X at (pin_y, pin_z), X +-lug_x; red A-mast legs 0.12 from the lug feet (behind the
    lugs) to a grey top-link bracket with a pin hole at (top_y, top_z); red cross bar between the legs"""
    fx, fy, fz = lug_x, pin_y - 0.10, pin_z - 0.10
    tx, ty, tz = 0.07, top_y - 0.11, top_z + 0.01
    for s in (-1, 1):
        sweep(P, f'mast_leg{s}', V(s * fx, fy, fz), V(s * tx, ty, tz), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], lambda j, k: RED if k in (1, 5) else RED_D, RED_D, RED_D, ref=(0, 0, 1))
        plate_x(P, f'lug{s}', s * lug_x - 0.04, s * lug_x + 0.04, pin_y, pin_z, 0.22, 0.14, 0.03, 0.035, METAL, METAL, METAL_D)
    cy = cross_y if cross_y is not None else fy + 0.40 * (ty - fy)
    t = (cy - fy) / (ty - fy); xc = fx + (tx - fx) * t; zc = fz + (tz - fz) * t
    sweep(P, 'mast_cross', V(-(xc + 0.015), cy, zc), V(xc + 0.015, cy, zc), chamf_rect(0.10, 0.10, 0.02),
          [(0, 1, 0), (1, 1, 0)], lambda j, k: RED if k in (1, 7) else RED_D, RED_D, RED_D, ref=(0, 0, 1))
    plate_x(P, 'top_bracket', -0.12, 0.12, top_y, top_z, 0.20, 0.14, 0.03, 0.035, METAL, METAL, METAL_D)
    return dict(foot=(fx, fy, fz), top=(tx, ty, tz))


def drawbar_eye(P, n, cx, cy, cz, slot=METAL_D):
    """shared drawbar ring eye: octagonal outer 0.24, hole 0.08, 0.08 thick, hole axis vertical, centred (cx, cy, cz)"""
    out = [(cx + 0.12 * math.cos(math.pi / 8 + k * math.pi / 4), cz + 0.12 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    hole = [(cx + 0.04 * math.cos(math.pi / 8 + k * math.pi / 4), cz + 0.04 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    plate_y(P, n, cy - 0.04, cy + 0.04, out, [hole], slot, slot, slot)


def mate_check(sc, coll, obs, blend, cname, mine, theirs, out_png=None, view=(0.75, -0.65, 0.45), extra=(), focus=None):
    """temporary copy of a partner model from its exported .blend; partner root moved so its point `theirs` coincides
    with my point `mine`; prints error, overlaps, min distances; optional render; copy removed afterwards"""
    if not os.path.isfile(blend):
        print('MATE: partner blend missing', blend); return
    before = set(bpy.data.collections); before_m, before_i = set(bpy.data.materials), set(bpy.data.images)
    before_o = set(bpy.data.objects)
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == cname]
    pcoll = dst.collections[0]; sc.collection.children.link(pcoll)
    proot = next(o for o in pcoll.objects if o.type == 'EMPTY' and o.parent is None)
    ppt = next(o for o in pcoll.objects if o.name.split('.')[0] == theirs)
    mpt = next(o for o in coll.objects if o.name.split('.')[0] == mine)
    sc.view_layers[0].update()
    loc = proot.matrix_world.inverted() @ ppt.matrix_world
    proot.matrix_world = mpt.matrix_world @ loc.inverted()
    sc.view_layers[0].update()
    d = (ppt.matrix_world.translation - mpt.matrix_world.translation).length
    print(f'MATE {cname}.{theirs} -> {mine}: position error {d:.6f} m, rot partner {tuple(round(math.degrees(a), 3) for a in ppt.matrix_world.to_euler())} '
          f'mine {tuple(round(math.degrees(a), 3) for a in mpt.matrix_world.to_euler())}')
    for a, b in extra:
        ea = next(o for o in coll.objects if o.name.split('.')[0] == a); eb = next(o for o in pcoll.objects if o.name.split('.')[0] == b)
        print(f'  MATE extra {a} <-> partner {b}: distance {(ea.matrix_world.translation - eb.matrix_world.translation).length:.4f} m')
    pm = [o for o in pcoll.objects if o.type == 'MESH']; total = 0
    for mo in obs.values():
        mb = bvh_world(mo)
        for po in pm:
            n = len(mb.overlap(bvh_world(po))); total += n
            if n: print(f'  MATE overlap {mo.name} x {po.name}: {n} face pairs')
    for po in pm:
        pb = bvh_world(po)
        dmin = min(pb.find_nearest(mo.matrix_world @ v.co)[3] for mo in obs.values() for v in mo.data.vertices)
        print(f'  MATE min distance my meshes -> {po.name}: {dmin * 1000:.1f} mm')
    print(f'MATE total overlapping face pairs {total}; partner min height {min((o.matrix_world @ v.co).z for o in pm for v in o.data.vertices):.4f} '
          f'| my min height {min((o.matrix_world @ v.co).z for o in obs.values() for v in o.data.vertices):.4f}')
    if out_png:
        render(sc, coll, out_png, view, 0.80, (1280, 800), extra=pcoll, lens=50)
        if focus:
            render(sc, coll, out_png.replace('.png', '_close.png'), focus, 0.80, (960, 600), extra=pcoll, lens=50, focus=mpt)
    for o in list(pcoll.all_objects):
        dd = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(dd, bpy.types.Mesh) and dd.users == 0: bpy.data.meshes.remove(dd)
    for c in set(bpy.data.collections) - before: bpy.data.collections.remove(c)
    for m in set(bpy.data.materials) - before_m:
        if m.users == 0: bpy.data.materials.remove(m)
    for i in set(bpy.data.images) - before_i:
        if i.users == 0: bpy.data.images.remove(i)
    sc.view_layers[0].update()
    print('MATE temp copy removed; leftover new objects', [o.name for o in set(bpy.data.objects) - before_o])


def report_points(coll, names):
    for nm in names:
        e = next(o for o in coll.objects if o.name.split('.')[0] == nm)
        print(f'  {nm} (Unity) {unity_of(e)} parent {e.parent.name if e.parent else None} rot {tuple(round(a, 4) for a in e.matrix_world.to_euler())}')


def clearance(obs, wheel_names, body_names=('Body',)):
    for wn in wheel_names:
        wo = obs[wn]; wb = bvh_world(wo); wc = wo.matrix_world.translation
        R = max(wo.dimensions[1], wo.dimensions[2]) / 2
        for bn in body_names:
            if bn not in obs: continue
            bb = bvh_world(obs[bn])
            dmin = min((bb.find_nearest(wo.matrix_world @ v.co)[3] for v in wo.data.vertices
                        if (wo.matrix_world @ v.co - wc).length > R * 0.72), default=None)
            print(f'  {wn} x {bn}: overlap pairs {len(bb.overlap(wb))} (axle only expected) | min tyre->{bn} {dmin:.3f} m')




def cyl_ring(z, apo, n=16, cy=0.0, cx=0.0):
    rc = apo / math.cos(math.pi / n)
    return [V(cx + rc * math.cos(math.pi / n + 2 * math.pi * k / n), cy + rc * math.sin(math.pi / n + 2 * math.pi * k / n), z) for k in range(n)]


def chassis_part():
    P = Part('Chassis')
    hy, hz = HITCH_F
    # frame rails, cross members, rear boom carrier with posts and pivot pins, tank saddles, axle with hangers
    for s in (-1, 1):
        tbox(P, f'rail{s}', min(s * 0.48, s * 0.62), max(s * 0.48, s * 0.62), 0.75, 0.91, REAR_END + 0.14, 1.40, 0.02, METAL, METAL, METAL_D)
    for z in (-1.60, 0.60):
        tbox(P, f'cross{z:+.1f}', -0.50, 0.50, 0.77, 0.89, z - 0.06, z + 0.06, 0, METAL, METAL, METAL_D)
    tbox(P, 'boom_carrier', -1.20, 1.20, 0.76, 0.92, REAR_END, REAR_END + 0.15, 0.02, METAL, METAL, METAL_D)
    bx, by, bz = BOOM_PIV
    for s in (-1, 1):
        tbox(P, f'boom_post{s}', min(s * 1.04, s * 1.16), max(s * 1.04, s * 1.16), 0.85, 2.30, REAR_END + 0.10, bz - 0.085, 0,
             METAL, METAL, METAL_D)
        rod(P, f'boom_pin{s}', (s * bx, 2.20, bz), (s * bx, 2.38, bz), 0.06, METAL_D, METAL_D)
        tbox(P, f'boom_pin_arm{s}', min(s * 1.04, s * 1.16), max(s * 1.04, s * 1.16), 2.28, 2.36, bz - 0.09, bz + 0.03, 0,
             METAL, METAL, METAL_D)
        # front boom rest: bar from the rail out, post up to the boom bottom rail
        tbox(P, f'rest_bar{s}', min(s * 0.55, s * 1.19), max(s * 0.55, s * 1.19), 0.80, 0.90, 0.95, 1.05, 0, METAL, METAL, METAL_D)
        tbox(P, f'rest_post{s}', min(s * 1.12, s * 1.18), max(s * 1.12, s * 1.18), 0.82, BOOM_Y0 - 0.03, 0.96, 1.04, 0, METAL, METAL, METAL_D)
    for z in (-1.20, 0.80):
        tbox(P, f'saddle{z:+.1f}', -0.62, 0.62, 0.88, 1.12, z - 0.08, z + 0.08, 0, METAL, METAL, METAL_D)
    tbox(P, 'axle', -1.00, 1.00, 0.58, 0.72, WHEEL['z'] - 0.07, WHEEL['z'] + 0.07, 0, METAL_D, METAL_D, METAL_D)
    for s in (-1, 1):
        tbox(P, f'axle_hanger{s}', min(s * 0.50, s * 0.60), max(s * 0.50, s * 0.60), 0.70, 0.78, WHEEL['z'] - 0.06, WHEEL['z'] + 0.06, 0,
             METAL_D, METAL_D, METAL_D)
    # tank: 16-segment cylinder along Z with chamfered flat ends, lower facets darker; straps; filler dome; beacon
    ty, z0, z1, r = TANK['y'], TANK['z0'], TANK['z1'], TANK['r']
    rings = [cyl_ring(z0, r - 0.06, cy=ty), cyl_ring(z0 + 0.06, r, cy=ty), cyl_ring(z1 - 0.06, r, cy=ty), cyl_ring(z1, r - 0.06, cy=ty)]
    lower = lambda k: math.sin(math.pi / 16 + 2 * math.pi * (k + 0.5) / 16) < -0.05
    P.loft('tank', rings, lambda j, k: RED_D if lower(k) else RED, RED, RED)
    for z in (-1.10, 0.70):
        P.loft(f'strap{z:+.1f}', [cyl_ring(z - 0.04, r + 0.015, cy=ty), cyl_ring(z + 0.04, r + 0.015, cy=ty)], METAL, METAL, METAL)
    dz = 0.55
    dome = [[V(p.x, p.z, dz + p.y) for p in ring] for ring in (cyl_ring(ty + r - 0.10, 0.30, 8), cyl_ring(2.94, 0.30, 8), cyl_ring(3.00, 0.24, 8))]
    P.loft('dome', dome, lambda j, k: METAL if j < 1 else METAL_L, METAL_D, METAL_L)
    beacon = [[V(p.x, p.z, -0.10 + p.y) for p in ring] for ring in (cyl_ring(ty + r - 0.06, 0.07, 8), cyl_ring(ty + r + 0.14, 0.07, 8))]
    P.loft('beacon', beacon, SIGNAL, SIGNAL, SIGNAL)
    # ladder at the rear left: platform on the rails, two rails bent into the tank end, three rungs (galvanised, slot 9)
    tbox(P, 'platform', -0.62, 0.0, 0.88, 0.93, -2.40, -2.00, 0, METAL_L, METAL_L, METAL_D)
    for x in (-0.45, -0.15):
        tbox(P, f'ladder_rail{x:+.2f}', x - 0.03, x + 0.03, 0.90, 2.45, -2.04, -1.98, 0, METAL_L, METAL_L, METAL_L)
        sweep(P, f'ladder_top{x:+.2f}', V(x, 2.42, -2.01), V(x, 2.62, -1.82), chamf_rect(0.06, 0.06, 0.01),
              [(0, 1, 0), (1, 1, 0)], METAL_L, METAL_L, METAL_L, ref=(1, 0, 0))
    for y in (1.30, 1.70, 2.10):
        tbox(P, f'rung{y:.2f}', -0.47, -0.13, y, y + 0.05, -2.03, -1.99, 0, METAL_L, METAL_L, METAL_L)
    # shared drawbar: A-beams from the rails to a single beam into the ring eye (Hitch_Front at the eye centre)
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.55, 0.83, 1.30), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    rod(P, 'pto_stub', (0, PTO_F[0] - 0.06, hz - 0.42), (0, PTO_F[0] - 0.06, hz - 0.30), 0.06, METAL_D, METAL_D, seg=6)
    return P


def boom_part(s):
    P = Part('Boom_' + ('L' if s < 0 else 'R'))
    bx, by, bz = BOOM_PIV; x = s * BOOM_X
    X = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
    k0, k1 = X(1.04, 1.24)
    tbox(P, 'knuckle', k0, k1, 1.58, 2.22, bz - 0.09, bz + 0.09, 0.02, METAL, METAL, METAL_D)
    ra, rb = X(BOOM_X - 0.035, BOOM_X + 0.035)
    ta, tb = X(BOOM_X - 0.0375, BOOM_X + 0.0375)
    tip0 = BOOM_TIP - 0.50
    for y in (BOOM_Y0, BOOM_Y1):
        tbox(P, f'rail{y:.2f}', ra, rb, y - 0.035, y + 0.035, bz + 0.05, BOOM_TIP - 0.10, 0, METAL_D, METAL_D, METAL_D)
    za, zb = bz + 0.09, BOOM_TIP - 0.25
    n = 6
    for i in range(n):
        z_a = za + (zb - za) * i / n; z_b = za + (zb - za) * (i + 1) / n
        ya, yb = (BOOM_Y0, BOOM_Y1) if i % 2 == 0 else (BOOM_Y1, BOOM_Y0)
        sweep(P, f'diag{i}', V(x, ya, z_a), V(x, yb, z_b), chamf_rect(0.06, 0.06, 0.01), [(0, 1, 0), (1, 1, 0)],
              METAL, METAL, METAL, ref=(1, 0, 0))
    pa, pb = X(BOOM_X - 0.03, BOOM_X + 0.03)
    tbox(P, 'post_end', pa, pb, BOOM_Y0, BOOM_Y1, BOOM_TIP - 0.28, BOOM_TIP - 0.22, 0, METAL, METAL, METAL)
    oa, ob = X(1.13, 1.25)
    tbox(P, 'tip_block', oa, ob, BOOM_Y0 - 0.06, BOOM_Y1 + 0.06, BOOM_TIP - 0.245, BOOM_TIP + 0.08, 0.03, SIGNAL, SIGNAL, SIGNAL)

    return P


def wheel_parts():
    out = []
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
        wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=WHEEL['lug_h'])
        out.append((P, c))
    return out
