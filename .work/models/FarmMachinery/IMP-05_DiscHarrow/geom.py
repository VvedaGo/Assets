# geom.py - base geometry of IMP-05, split out of the 2026-11-24 build.py (Э7). Imported by build.py; design
# numbers and part functions only. Unity coordinates.
import math, bmesh, bpy
from mathutils import Vector, Matrix
from fm_common import *

# ---------------- design numbers (Unity coordinates, metres; root on the ground at the bbox centre) ----------------
# No preview reference exists (owner decision 2026-11-24): built from IMP-05.3d.md. Fold geometry adjusted, see notes.md:
# hinge on the disc-axle side of the frame edge at Y 0.50 (spec 0.67) and fold 90 deg (spec ~65 deg), the only layout
# that keeps the folded discs inside the 2.6 m transport width with 0.70 m discs hanging under the wing arm.
HITCH_F = (0.55, 2.50)                           # Hitch_Front = drawbar eye centre (y, z), spec
REAR_END = -2.611                                # rear cross member = -(eye front 2.611): root stays at the bbox centre
HINGE = (0.80, 0.50)                             # Wing hinge (|x|, y), axis Z; rest = Transport (wing folded up 90 deg)
GANG_Z = (0.55, -1.85)                           # front / rear gang axle line at X 0
GANG_ANG = math.radians(12)                      # front gang V (outer ends back), rear gang inverted V (outer ends forward)
DISC_R, DISC_T, DISC_Y = 0.35, 0.04, 0.35        # 12-segment disc apothem, thickness, centre height (bottom at Y 0)
CENTRAL_X = (0.15, 0.45)                         # central section discs (each side)
WING_U = (0.30, 0.55, 0.80, 1.05)                # wing discs, distance from the hinge along the gang (first one clears the ear)
WHEEL = dict(d=0.90, w=0.30, x=0.70, y=0.45, z=-0.80, lugs=12)
RAIL_X = (0.24, 0.36)                            # central frame rails (inner, outer |x|): between the central discs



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




def gang_z(g, x):
    """axle line of gang g (0 front V, 1 rear inverted V) at |x|"""
    return GANG_Z[g] + (-1 if g == 0 else 1) * math.tan(GANG_ANG) * abs(x)


def gang_dir(g, s):
    """unit direction along gang g going outward on side s (+1 right, -1 left), in the XZ plane"""
    dz = (-1 if g == 0 else 1) * math.tan(GANG_ANG)
    v = V(s, 0, dz); return v.normalized()


def disc(P, n, c, a, down=None):
    """flat 12-segment disc (apothem DISC_R, a flat side towards `down`), chamfered rim (slot 8), faces slot 7,
    thickness DISC_T, axis a"""
    a = Vector(a).normalized(); k = 12
    dn = Vector(down) if down is not None else V(0, -1, 0)
    e3 = (-dn - a * a.dot(-dn)).normalized(); e2 = a.cross(e3).normalized()
    def ring(off, apo):
        rc = apo / math.cos(math.pi / k)
        return [c + a * off + e2 * (rc * math.cos(math.pi / k + 2 * math.pi * i / k)) + e3 * (rc * math.sin(math.pi / k + 2 * math.pi * i / k)) for i in range(k)]
    h = DISC_T / 2
    P.loft(n, [ring(-h, DISC_R), ring(h - 0.015, DISC_R), ring(h, DISC_R - 0.02)], METAL_D, METAL, METAL)   # chamfer on the working face


def bar(P, n, p0, p1, w, h, slot, ref=None, chamf=False):
    """straight member; plain 4-sided section for small hangers/struts/axles (budget), chamfered for the main arms"""
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
    if ref is None: ref = (0, 1, 0) if abs(d.y) < 0.9 else (1, 0, 0)
    prof = chamf_rect(w, h, min(w, h) * 0.15) if chamf else [(w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]
    sweep(P, n, p0, p1, prof, [(0, 1, 0), (1, 1, 0)], slot, METAL_D, METAL_D, ref=ref)


def frame_part():
    P = Part('Frame')
    hy, hz = HITCH_F; r0, r1 = RAIL_X
    for s in (-1, 1):
        tbox(P, f'rail{s}', min(s * r0, s * r1), max(s * r0, s * r1), 0.60, 0.74, REAR_END + 0.10, 1.33, 0.02, METAL, METAL, METAL_D)
    for nm, z0, z1 in (('front', 1.20, 1.34), ('mid', -0.86, -0.74), ('rear', REAR_END, REAR_END + 0.14)):
        tbox(P, f'cross_{nm}', -r1 - 0.01, r1 + 0.01, 0.62, 0.72, z0, z1, 0, METAL, METAL, METAL_D)
        tbox(P, f'cover_{nm}', -r1, r1, 0.73, 0.79, max(z0 - 0.10, REAR_END + 0.005), z1 + 0.10, 0.02, RED, RED_D, RED_D)
    # central gang sections: V-shaped axles, 4 discs each, hangers, gang beams with struts to the cross members
    for g in (0, 1):
        for s in (-1, 1):
            d = gang_dir(g, s)
            a0 = V(0, DISC_Y, gang_z(g, 0)); a1 = V(s * 0.66, DISC_Y, gang_z(g, 0.66))
            bar(P, f'axle{g}{s}', a0 - d * 0.04, a1, 0.08, 0.08, METAL_D)
            for i, x in enumerate(CENTRAL_X):
                disc(P, f'disc{g}{s}{i}', V(s * x, DISC_Y, gang_z(g, x)) + V(0, 0, 0), d)
            hx = 0.30
            bar(P, f'hanger{g}{s}', V(s * hx, DISC_Y, gang_z(g, hx)), V(s * hx, 0.84, gang_z(g, hx)), 0.07, 0.07, METAL)
            bar(P, f'gang_beam{g}{s}', V(0, 0.84, gang_z(g, 0)) - d * 0.04, V(s * 0.33, 0.84, gang_z(g, 0.33)), 0.10, 0.10, METAL, chamf=True)
            zt = 1.27 if g == 0 else -0.80
            bar(P, f'gang_strut{g}{s}', V(s * 0.25, 0.80, gang_z(g, 0.25)), V(s * 0.25, 0.70, zt), 0.07, 0.07, METAL)
        # hinge ears: a bar on the rail top over the outer central disc, then a drop to the wing knuckle on the hinge axis
        for s in (-1, 1):
            hz_ = gang_z(g, HINGE[0])
            tbox(P, f'hinge_ear{g}{s}', min(s * r0, s * (HINGE[0] - 0.03)), max(s * r0, s * (HINGE[0] - 0.03)),
                 0.71, 0.76, hz_ - 0.07, hz_ + 0.07, 0.01, METAL, METAL, METAL_D)
            tbox(P, f'hinge_drop{g}{s}', min(s * (HINGE[0] - 0.08), s * (HINGE[0] - 0.01)), max(s * (HINGE[0] - 0.08), s * (HINGE[0] - 0.005)),
                 HINGE[1] - 0.08, 0.75, hz_ - 0.065, hz_ + 0.065, 0, METAL_D, METAL_D, METAL_D)
    # wheel axle hangers and stubs under the mid cross member
    for s in (-1, 1):
        tbox(P, f'wheel_hanger{s}', min(s * r0, s * r1), max(s * r0, s * r1), WHEEL['y'] - 0.06, 0.63, WHEEL['z'] - 0.06, WHEEL['z'] + 0.06, 0,
             METAL_D, METAL_D, METAL_D)
        rod(P, f'wheel_axle{s}', (s * (r0 + 0.04), WHEEL['y'], WHEEL['z']), (s * 0.665, WHEEL['y'], WHEEL['z']), 0.04, METAL_D, METAL_D)
    # shared drawbar: A-beams from the rail fronts to a single beam into the ring eye
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * 0.30, 0.67, 1.25), V(s * 0.07, hy + 0.01, hz - 0.28), chamf_rect(0.12, 0.12, 0.02),
              [(0, 1, 0), (1, 1, 0)], METAL, METAL_D, METAL_D, ref=(0, 1, 0))
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.34, hz - 0.10, 0.015, METAL, METAL, METAL_D)
    drawbar_eye(P, 'eye', 0, hy, hz)
    return P


def wing_part(s):
    """wing in its WORK layout (u along the gang outward from the hinge, v up), then folded 90 deg up about the Z hinge:
    x = s * (HINGE_x - v), y = HINGE_y + u"""
    P = Part('Wing_' + ('L' if s < 0 else 'R'))
    hxa, hya = HINGE
    def W(u, v, g):
        """work-layout point on gang g -> folded transport point"""
        x = hxa + u * math.cos(GANG_ANG); z = gang_z(g, x)
        return V(s * (hxa - v), hya + u * math.cos(GANG_ANG), z)
    for g in (0, 1):
        dz = gang_z(g, hxa + 1.0) - gang_z(g, hxa)
        a = V(0, 1.0, dz).normalized()                  # folded gang direction (up, with the V skew in Z)
        zc = gang_z(g, hxa)
        tbox(P, f'knuckle{g}', min(s * (hxa - 0.035), s * (hxa + 0.19)), max(s * (hxa - 0.035), s * (hxa + 0.19)),
             hya - 0.08, hya + 0.07, zc - 0.06, zc + 0.06, 0.015, METAL_D, METAL_D, METAL_D)
        v_ax = DISC_Y - hya
        bar(P, f'axle{g}', W(0.04, v_ax, g), W(1.14, v_ax, g), 0.08, 0.08, METAL_D, ref=(1, 0, 0))
        for i, u in enumerate(WING_U):
            disc(P, f'disc{g}{i}', W(u, v_ax, g), a, down=V(s, 0, 0))
        v_arm = 0.84 - hya
        bar(P, f'arm{g}', W(0.30, v_arm, g), W(1.24, v_arm, g), 0.12, 0.12, METAL, ref=(1, 0, 0), chamf=True)
        for u in (0.42, 0.92):
            bar(P, f'hanger{g}_{u:.1f}', W(u, v_ax, g), W(u, v_arm, g), 0.07, 0.07, METAL, ref=(0, 0, 1))
    # longitudinal wing beam joining the two arm ends, orange tip blocks at both ends
    p_f, p_r = W(1.18, 0.84 - hya, 0), W(1.18, 0.84 - hya, 1)
    bar(P, 'wing_beam', p_r + V(0, 0, -0.06), p_f + V(0, 0, 0.06), 0.12, 0.12, METAL, ref=(0, 1, 0), chamf=True)
    for nm, p, dzs in (('tip_front', p_f, 1), ('tip_rear', p_r, -1)):
        tbox(P, nm, p.x - 0.075, p.x + 0.075, p.y - 0.075, p.y + 0.075, p.z + dzs * 0.05 - 0.075, p.z + dzs * 0.05 + 0.075, 0.02,
             SIGNAL, SIGNAL, SIGNAL)
    return P


def wheel_parts():
    out = []
    for nm, s in (('Wheel_L', -1), ('Wheel_R', 1)):
        P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], WHEEL['z'])
        wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s)
        out.append((P, c))
    return out
