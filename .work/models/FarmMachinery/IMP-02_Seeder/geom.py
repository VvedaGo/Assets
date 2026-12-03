# geom.py - base geometry of IMP-02, split out of the 2026-11-24 build.py (Э7). Imported by build.py; design
# numbers and part functions only. Unity coordinates.
import math, bmesh, bpy
from mathutils import Vector, Matrix
from fm_common import *

# ---------------- design numbers (Unity coordinates, metres; root on the ground at the bbox centre) ----------------
PIN_Z = 0.85                                     # lower lug pin axes (X +-0.45, Y 0.60) -> Link3P_Front (spec, item 6)
TOP = (1.12, 0.64)                               # mast top-link bracket (y, z): as high as a TRC-01 top link allows (clear by 1.5 cm)
WHEEL = dict(d=0.70, w=0.18, x=1.34, y=0.35, z=-0.25, lugs=12)
COULTER_X = [-1.12 + 0.28 * i for i in range(9)]       # spec +-1.32 would cut into the wheels (X 1.25..1.43)
PRESS_X = [-1.16 + 0.29 * i for i in range(9)]
PRESS = (0.30, -0.735)                           # press bar (y, z); wheel back at Z -0.92 = -(lug front 0.92)
LID_PIV = (1.35, -0.45)                          # Lid hinge (y, z), axis X
MARKER = (1.47, 0.70, -0.65)                     # Marker hinge (|x|, y, z), axis Z; folded = arm up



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




def frame_part():
    P = Part('Frame')
    # shared three-point linkage frame (cross bar raised to 0.85 so it clears a tractor drawbar fork)
    linkage_frame(P, PIN_Z, TOP[0], TOP[1], cross_y=0.85)
    for s in (-1, 1):
        sweep(P, f'mast_strut{s}', V(s * 0.08, TOP[0] - 0.06, TOP[1] - 0.06), V(s * 0.35, 0.50, 0.02), chamf_rect(0.08, 0.08, 0.015),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(1, 0, 0))
        tbox(P, f'lug_bar{s}', min(s * 0.40, s * 0.50), max(s * 0.40, s * 0.50), 0.44, 0.56, 0.02, PIN_Z - 0.09, 0.0, METAL, METAL, METAL_D)
    # tool bar: front and rear beams, side plates, axle stubs, marker brackets
    tbox(P, 'beam_front', -1.19, 1.19, 0.40, 0.54, -0.06, 0.06, 0.02, METAL, METAL, METAL_D)
    tbox(P, 'beam_rear', -1.19, 1.19, 0.40, 0.54, -0.56, -0.44, 0.02, METAL, METAL, METAL_D)
    for s in (-1, 1):
        tbox(P, f'side_plate{s}', min(s * 1.13, s * 1.20), max(s * 1.13, s * 1.20), 0.30, 0.565, -0.57, 0.07, 0, METAL, METAL, METAL_D)
        rod(P, f'axle{s}', (s * 1.18, WHEEL['y'], WHEEL['z']), (s * 1.32, WHEEL['y'], WHEEL['z']), 0.04, METAL_D, METAL_D)
        mx, my, mz = MARKER
        tbox(P, f'marker_post{s}', min(s * 1.135, s * 1.195), max(s * 1.135, s * 1.195), 0.45, my - 0.03, mz - 0.07, -0.53, 0,
             METAL, METAL, METAL_D)
        tbox(P, f'marker_bracket{s}', min(s * 1.15, s * 1.50), max(s * 1.15, s * 1.50), 0.62, my + 0.02, mz - 0.065, -0.545, 0,
             METAL, METAL, METAL_D)
    # hopper: chamfered trapezoid box, straps, orange reflectors, supports
    def ring(y, hx, hz, d=0.0): return [V(-hx + d, y, -hz + d), V(hx - d, y, -hz + d), V(hx - d, y, hz - d), V(-hx + d, y, hz - d)]
    hs = lambda j, k: (RED if k in (0, 2) else RED_D) if j == 0 else RED
    P.loft('hopper', [ring(0.75, 1.25, 0.30), ring(1.29, 1.40, 0.45), ring(1.35, 1.40, 0.45, 0.06)], hs, RED_D, RED)
    for x in (-0.70, 0.70):
        prism_x(P, f'strap{x:+.1f}', x - 0.04, x + 0.04, [(0.315, 0.74), (0.466, 1.30), (-0.466, 1.30), (-0.315, 0.74)], METAL, METAL, METAL)
    for s in (-1, 1):
        tbox(P, f'reflector{s}', min(s * 1.05, s * 1.20), max(s * 1.05, s * 1.20), 1.10, 1.20, 0.39, 0.44, 0, SIGNAL, SIGNAL, SIGNAL)
        rod(P, f'support_f{s}', (s * 0.95, 0.50, 0.0), (s * 0.95, 0.80, 0.0), 0.04, METAL, METAL_D)
        sweep(P, f'support_r{s}', V(s * 0.95, 0.50, -0.50), V(s * 0.95, 0.80, -0.20), chamf_rect(0.07, 0.07, 0.01),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(1, 0, 0))
    # coulters: wedge shoes under the front beam, pointed forward, bottom at Y 0.12
    for i, x in enumerate(COULTER_X):
        prism_x(P, f'coulter{i}', x - 0.05, x + 0.05, [(-0.10, 0.12), (0.20, 0.12), (0.05, 0.44), (-0.05, 0.44)],
                lambda k: (METAL_D, METAL_D, METAL, METAL)[k], METAL_D, METAL_D)
    # press row: hangers from the rear beam, bar, nine narrow press wheels (merged, not Wheel_*)
    py, pz = PRESS
    for x in (-1.015, -0.435, 0.435, 1.015):
        sweep(P, f'press_hanger{x:+.2f}', V(x, 0.46, -0.50), V(x, py, pz), chamf_rect(0.06, 0.06, 0.01),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(1, 0, 0))
    rod(P, 'press_bar', (-1.19, py, pz), (1.19, py, pz), 0.035, METAL, METAL_D)
    for i, x in enumerate(PRESS_X):
        rod(P, f'press_wheel{i}', (x - 0.04, py, pz), (x + 0.04, py, pz), 0.20, TYRE, METAL_D)
    return P


def lid_part():
    P = Part('Lid')
    tbox(P, 'plate', -1.35, 1.35, 1.351, 1.40, -0.40, 0.40, 0.02, RED, RED_D, RED_D, RED)
    tbox(P, 'handle', -0.15, 0.15, 1.39, 1.46, 0.26, 0.33, 0.01, METAL, METAL, METAL_D)
    for x in (-0.90, 0.0, 0.90):
        tbox(P, f'hinge{x:+.1f}', x - 0.12, x + 0.12, 1.39, 1.44, -0.42, -0.30, 0.01, METAL, METAL, METAL_D)
    return P


def marker_part(s):
    P = Part('Marker_' + ('L' if s < 0 else 'R'))
    mx, my, mz = MARKER; x = s * mx
    tbox(P, 'arm', x - 0.05, x + 0.05, my, 1.52, mz - 0.05, mz + 0.05, 0.015, METAL, METAL, METAL_D)
    rod(P, 'disc', (x - 0.02, 1.50, mz), (x + 0.02, 1.50, mz), 0.20, METAL_D, METAL_D)
    rod(P, 'hub', (x - 0.045, 1.50, mz), (x + 0.045, 1.50, mz), 0.05, METAL, METAL_D)
    tbox(P, 'reflector', x - 0.04, x + 0.04, 1.05, 1.15, mz + 0.045, mz + 0.07, 0, SIGNAL, SIGNAL, SIGNAL)
    return P


def wheel_parts():
    out = []
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
        wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s)
        out.append((P, c))
    return out
