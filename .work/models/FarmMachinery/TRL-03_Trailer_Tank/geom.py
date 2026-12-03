# geom.py - base geometry of TRL-03, split out of the 2026-11-24 build.py (Э7). Imported by build.py; design
# numbers and part functions only. Unity coordinates.
import math, bmesh, bpy
from mathutils import Vector, Matrix
from fm_common import *

CENTER_X = False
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


def xbox(P, n, x0, x1, y0, y1, z0, z1, side=METAL, top=METAL, bot=METAL_D):
    """box with sorted bounds (convenience for mirrored parts)"""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    tbox(P, n, x0, x1, y0, y1, z0, z1, 0, top, side, bot)


def rod(P, n, p0, p1, r, slot, cap, seg=8):
    a = Vector(p1) - Vector(p0)
    ref = (0, 1, 0) if abs(a.normalized().y) < 0.9 else (1, 0, 0)
    sweep(P, n, Vector(p0), Vector(p1), ngon(r, seg, math.pi / seg), [(0, 1, 0), (1, 1, 0)], slot, cap, cap, ref=ref)


def beam(P, n, p0, p1, w, h, side, top=None, bot=None, c=0.015, ref=(0, 1, 0)):
    """chamfered rectangular bar between two points; w across (horizontal), h along ref"""
    t = top if top is not None else side; b = bot if bot is not None else side
    sweep(P, n, Vector(p0), Vector(p1), chamf_rect(w, h, c), [(0, 1, 0), (1, 1, 0)], side, b, t, ref=ref)


def arch(P, n, cz, cy, r, th, xa, xb, angles, s_out=RED, s_side=RED_D):
    """mudguard: chamfered plate swept over a wheel (centre z, y), inner radius r, thickness th, across X xa..xb"""
    pts = [V(0, cy + r * math.sin(math.radians(t)), cz + r * math.cos(math.radians(t))) for t in angles]
    s = 1 if xb > xa else -1
    sec = [(0, xa), (0, xb), (-th + 0.03, xb), (-th, xb - s * 0.03), (-th, xa)]
    sl = {0: s_side, 1: s_side, 2: s_out, 3: s_out, 4: s_side}
    path_sweep(P, n, pts, (1, 0, 0), sec, lambda j, k: sl[k], s_side)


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


def plate_z(P, n, z0, z1, outline, holes, s_face, s_side, s_hole):
    """plate between z0 and z1 from an (x, y) outline with optional (x, y) hole loops (ATT-03)"""
    bm = P.bm
    o0 = [bm.verts.new((x, y, z0)) for x, y in outline]; o1 = [bm.verts.new((x, y, z1)) for x, y in outline]
    h0 = [[bm.verts.new((x, y, z0)) for x, y in h] for h in holes]; h1 = [[bm.verts.new((x, y, z1)) for x, y in h] for h in holes]
    faces = fill(P, [o0] + h0, s_face, (0, 0, 1)) + fill(P, [o1] + h1, s_face, (0, 0, 1)) + tube(P, o0, o1, s_side)
    for a, b in zip(h0, h1): faces += tube(P, a, b, s_hole)
    P.comp.append((n, faces, False))


def prism_x(P, n, x0, x1, zy, side, cap0, cap1):
    """prism along X of a closed (z, y) polygon; side(k) per polygon edge"""
    P.loft(n, [[V(x0, y, z) for z, y in zy], [V(x1, y, z) for z, y in zy]], lambda j, k: side(k) if callable(side) else side, cap0, cap1)


def cr(cx, cy, w, h, c):
    return [(cx + x, cy + y) for x, y in chamf_rect(w, h, c)]


def cyl_ring(z, apo, n=16, cy=0.0, cx=0.0, ph=None):
    ph = math.pi / n if ph is None else ph
    rc = apo / math.cos(math.pi / n)
    return [V(cx + rc * math.cos(ph + 2 * math.pi * k / n), cy + rc * math.sin(ph + 2 * math.pi * k / n), z) for k in range(n)]


def xring(x, apo, cy, cz, n=16, ph=None):
    """ring in a plane normal to X (for drums with axis X), apothem apo, centre (cy, cz)"""
    ph = math.pi / n if ph is None else ph
    rc = apo / math.cos(math.pi / n)
    return [V(x, cy + rc * math.cos(ph + 2 * math.pi * k / n), cz + rc * math.sin(ph + 2 * math.pi * k / n)) for k in range(n)]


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


def a_drawbar(P, hy, hz, x_root, y_root, z_root, slot=METAL, slot_d=METAL_D, tip_len=0.24):
    """shared A-drawbar (IMP-03 pattern): two 0.12 bars from (+-x_root, y_root, z_root) converging into a single tip block
    that holds the shared eye; Hitch_Front = eye centre (0, hy, hz)"""
    for s in (-1, 1):
        sweep(P, f'drawbar{s}', V(s * x_root, y_root, z_root), V(s * 0.07, hy + 0.01, hz - 0.10 - tip_len + 0.06),
              chamf_rect(0.12, 0.12, 0.02), [(0, 1, 0), (1, 1, 0)], slot, slot_d, slot_d, ref=(0, 1, 0))
    tbox(P, 'drawbar_tip', -0.07, 0.07, hy - 0.06, hy + 0.06, hz - 0.10 - tip_len, hz - 0.10, 0.015, slot, slot, slot_d)
    drawbar_eye(P, 'eye', 0, hy, hz)


def rear_fork(P, hy, hz, z_end, support_top=None, x=0.09):
    """rear drawbar fork (TRC-01 after the 2026-11-24 fix) around the pin Hitch_Rear (0, hy, hz): front plate 0.125-0.175
    ahead of the pin (+Z), bottom/top jaws back to z_end, vertical pin; support_top = y up to which the front plate rises
    (it joins the chassis above)"""
    yt = support_top if support_top is not None else hy + 0.095
    tbox(P, 'fork_front', -x, x, hy - 0.145, yt, hz + 0.125, hz + 0.175, 0, METAL, METAL, METAL_D)
    tbox(P, 'fork_bottom', -x, x, hy - 0.15, hy - 0.09, z_end, hz + 0.13, 0, METAL, METAL, METAL_D)
    tbox(P, 'fork_top', -x, x, hy + 0.09, hy + 0.15, z_end, hz + 0.13, 0, METAL, METAL, METAL_D)
    rod(P, 'fork_pin', (0, hy - 0.17, hz), (0, hy + 0.17, hz), 0.03, METAL_D, METAL_D)


def main():
    name, sc, coll, root, img, mat, obs = build()
    fingerprint(obs)
    os.makedirs(CHECK_DIR, exist_ok=True)
    if MODE == 'build':
        for tag, view in CHECK_VIEWS:
            render(sc, coll, os.path.join(CHECK_DIR, f'{ITEM_ID}_check_{tag}.png'), view, 0.80, (960, 600))
        if os.environ.get('PACK_NO_MATES') != '1':
            item_mates(sc, coll, obs)
    elif MODE == 'export':
        for sub in ('Meshes', 'Blend', 'Previews'): os.makedirs(os.path.join(ART, sub), exist_ok=True)
        fbx = os.path.join(ART, 'Meshes', name + '.fbx')
        with_scene(sc, globals().get('EXPORT_FN') or pc.export, name, coll, root, fbx)
        pc.save_lib(os.path.join(ART, 'Blend', name + '.blend'), coll, mat, img)
        hid = [o for o in coll.objects if o.name.split('.')[0] in globals().get('PREVIEW_HIDE', ())]
        for o in hid: o.hide_render = True                       # preview shows the reference state (e.g. Empty variant)
        render(sc, coll, os.path.join(ART, 'Previews', name + '_Preview.png'), REF_VIEW, 0.75, (1280, 800))
        for o in hid: o.hide_render = False
        if bpy.context.window:
            with_scene(sc, pc.verify, fbx)
        else:
            verify_headless(fbx, sc)


# ================= item =================
HF = (0.55, 3.10)                # Hitch_Front = shared eye centre (y, z)
WHEEL = dict(d=1.10, w=0.45, x=1.025, y=0.55, zf=-0.40, zr=-1.70, lugs=12, lug_h=0.088)
TANK = dict(y=1.78, r=0.93, z0=-2.45, z1=1.95)       # 16-gon apothem r (outer Ø1.86 across flats), flat facet on top
BANDS = (1.05, -1.35)
HATCH_Z = 0.30                   # hatch centre Z; lid Ø0.66 (12-sided)
TOP_Y = TANK['y'] + TANK['r']    # top facet height 2.71
RAIL_X, RAIL_Y = (0.50, 0.68), (0.70, 0.88)
REF_VIEW = (0.75, -0.62, 0.42)   # Blender dir target->camera: front-left 3/4, ~25 deg up (reference)
CHECK_VIEWS = [('ref', REF_VIEW), ('rear', (-0.6, 0.8, 0.45)), ('side', (1.0, 0.0, 0.05)), ('top', (0.001, -0.02, 1.0))]


def zring(z, apo, cy, n=16):
    return cyl_ring(z, apo, n, cy=cy)


def body_part():
    P = Part('Body')
    y0, y1 = RAIL_Y
    ty, r, z0, z1 = TANK['y'], TANK['r'], TANK['z0'], TANK['z1']
    # tank: 16 segments, two-step chamfered ends, upper facets red (5), lower facets dark red (6)
    rings = [zring(z0, 0.62 * r, ty), zring(z0 + 0.12, 0.90 * r, ty), zring(z0 + 0.30, r, ty),
             zring(z1 - 0.30, r, ty), zring(z1 - 0.12, 0.90 * r, ty), zring(z1, 0.62 * r, ty)]
    lower = lambda k: math.sin(math.pi / 16 + 2 * math.pi * (k + 0.5) / 16) < -0.05
    P.loft('tank', rings, lambda j, k: RED_D if lower(k) else RED, RED_D, RED)
    for i, zb in enumerate(BANDS):
        P.torus_loft(f'band{i}', [zring(zb - 0.06, r + 0.05, ty), zring(zb + 0.06, r + 0.05, ty),
                                  zring(zb + 0.06, r - 0.02, ty), zring(zb - 0.06, r - 0.02, ty)], METAL)
        for s in (-1, 1):
            xbox(P, f'saddle{i}{s}', s * 0.46, s * 0.76, y1 - 0.01, 1.16, zb - 0.09, zb + 0.09, METAL, METAL, METAL_D)
    # chassis: rails, cross members under the tank, running gear, mudguards, light bar, drawbar
    for s in (-1, 1):
        xa, xb = sorted((s * RAIL_X[0], s * RAIL_X[1]))
        tbox(P, f'rail{s}', xa, xb, y0, y1, -2.65, 1.95, 0.02, METAL, METAL, METAL_D)
    for i, (za, zb) in enumerate(((1.79, 1.93), (0.40, 0.54), (-1.12, -0.98), (-2.62, -2.48))):
        tbox(P, f'cross{i}', -0.51, 0.51, y0 + 0.02, y1 - 0.04, za, zb, 0, METAL, METAL, METAL_D)
    wy = WHEEL['y']
    for s in (-1, 1):
        xbox(P, f'hanger{s}', s * 0.52, s * 0.74, 0.60, y0 + 0.01, -1.13, -0.97, METAL_D, METAL, METAL_D)
        xbox(P, f'bogie{s}', s * 0.66, s * 0.76, wy - 0.07, wy + 0.07, WHEEL['zr'] - 0.20, WHEEL['zf'] + 0.20, METAL, METAL, METAL_D)
        xa, xb = s * 0.80, s * 1.25
        pts = [V(0, 0.92, -2.45), V(0, 1.14, -2.25), V(0, 1.14, 0.15), V(0, 0.92, 0.35)]
        path_sweep(P, f'mudguard{s}', pts, (1, 0, 0), [(0, xa), (0, xb), (0.06, xb), (0.06, xa)], RUBBER, RUBBER)
        xbox(P, f'mg_bracket{s}', s * 0.64, s * 0.82, 1.00, 1.15, -1.11, -0.99, METAL_D, METAL, METAL_D)
    for z in (WHEEL['zf'], WHEEL['zr']):
        rod(P, f'axle{z:+.2f}', (-0.98, wy, z), (0.98, wy, z), 0.06, METAL_D, METAL_D)
    tbox(P, 'light_bar', -1.10, 1.10, 0.74, 0.84, -2.70, -2.60, 0, METAL, METAL, METAL_D)
    for s in (-1, 1):
        xbox(P, f'reflector{s}', s * 0.92, s * 1.09, 0.75, 0.83, -2.715, -2.699, SIGNAL, SIGNAL, SIGNAL)
    a_drawbar(P, HF[0], HF[1], 0.59, y0 + 0.08, 1.88)
    zc = 2.40; t = (zc - 1.88) / (HF[1] - 0.28 - 1.88); xc = 0.59 + (0.07 - 0.59) * t; yc = y0 + 0.08 + (HF[0] + 0.01 - y0 - 0.08) * t
    tbox(P, 'drawbar_cross', -xc, xc, yc - 0.06, yc + 0.06, zc - 0.06, zc + 0.06, 0, METAL, METAL, METAL_D)
    # hatch collar (static), catwalk with supports and a short railing on the left
    P.loft('collar', [[V(p.x, p.z, HATCH_Z + p.y) for p in ring] for ring in (cyl_ring(TOP_Y - 0.03, 0.29, 12), cyl_ring(TOP_Y + 0.10, 0.29, 12))],
           METAL_L, METAL_L, METAL_L)
    tbox(P, 'catwalk', -0.30, 0.30, 2.78, 2.82, 0.72, 1.62, 0, METAL_L, METAL_L, METAL_D)
    for z in (0.85, 1.48):
        tbox(P, f'cw_support{z}', -0.14, 0.14, TOP_Y - 0.02, 2.781, z - 0.05, z + 0.05, 0, METAL, METAL, METAL_D)
    for z in (0.78, 1.56):
        tbox(P, f'rail_post{z}', -0.29, -0.23, 2.819, 3.04, z - 0.03, z + 0.03, 0, METAL_L, METAL_L, METAL_L)
    tbox(P, 'rail_top', -0.295, -0.225, 3.00, 3.06, 0.73, 1.61, 0, METAL_L, METAL_L, METAL_L)
    tbox(P, 'rail_mid', -0.285, -0.235, 2.89, 2.94, 0.78, 1.56, 0, METAL_L, METAL_L, METAL_L)
    # ladder at the rear left: two rails stood off the tank on two brackets, four rungs (slot 9)
    lx = -1.05
    for zl in (-1.70, -2.02):
        tbox(P, f'ladder_rail{zl}', lx - 0.03, lx + 0.03, 1.26, 2.46, zl - 0.03, zl + 0.03, 0, METAL_L, METAL_L, METAL_L)
    for yb, xin in ((1.52, -0.86), (2.30, -0.74)):
        tbox(P, f'ladder_bracket{yb}', lx + 0.02, xin, yb - 0.04, yb + 0.04, -2.05, -1.67, 0, METAL, METAL, METAL_D)
    for yr in (1.40, 1.70, 2.00, 2.30):
        tbox(P, f'rung{yr}', lx - 0.025, lx + 0.025, yr - 0.025, yr + 0.025, -1.995, -1.725, 0, METAL_L, METAL_L, METAL_L)
    # rear outlet tap: 8-sided pipe from the lower end cap, valve block with a dark handle
    rod(P, 'tap_pipe', (0.30, 1.38, -2.35), (0.30, 1.38, -2.78), 0.10, METAL, METAL_D)
    tbox(P, 'valve', 0.17, 0.43, 1.26, 1.50, -2.70, -2.56, 0.02, METAL, METAL, METAL_D)
    tbox(P, 'valve_handle', 0.27, 0.33, 1.49, 1.62, -2.66, -2.60, 0, METAL_D, METAL_D, METAL_D)
    return P


def hatch_part():
    P = Part('Hatch')
    lid = [[V(p.x, p.z, HATCH_Z + p.y) for p in ring] for ring in (cyl_ring(TOP_Y + 0.099, 0.33, 12), cyl_ring(TOP_Y + 0.15, 0.33, 12))]
    P.loft('lid', lid, METAL_L, METAL, METAL_L)
    tbox(P, 'hinge', -0.10, 0.10, TOP_Y + 0.09, TOP_Y + 0.17, HATCH_Z - 0.40, HATCH_Z - 0.31, 0.02, METAL, METAL, METAL_D)
    tbox(P, 'handle', -0.06, 0.06, TOP_Y + 0.149, TOP_Y + 0.19, HATCH_Z + 0.25, HATCH_Z + 0.31, 0, METAL_D, METAL_D, METAL_D)
    return P


def wheel_parts():
    out = []
    for nm, s, z in (('Wheel_FL', -1, WHEEL['zf']), ('Wheel_FR', 1, WHEEL['zf']), ('Wheel_RL', -1, WHEEL['zr']), ('Wheel_RR', 1, WHEEL['zr'])):
        P = Part(nm); c = (s * WHEEL['x'], WHEEL['y'], z)
        wheel(P, c, WHEEL['d'], WHEEL['w'], WHEEL['lugs'], outer=s, lug_h=WHEEL['lug_h'])
        out.append((P, c, None))
    return out


def make_parts():
    return [(body_part(), (0, 0, 0), None), (hatch_part(), (0, TOP_Y + 0.13, HATCH_Z - 0.355), None)] + wheel_parts()


POINTS = [('Hitch_Front', (0, HF[0], HF[1]), None, 0)]
