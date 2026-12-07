"""Headless Blender: import each FMS_Garden_*.fbx, render audit panels into <cache>/<name>/*.png and write meta.json.
Usage: blender --background --factory-startup --python render_all.py -- <meshes_dir> <cache_dir> [name_filter_substring ...]"""
import sys, os, json, math
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
MESHES, CACHE = args[0], args[1]
FILTER = args[2:]
BG = 0xE9, 0xE9, 0xEC

def s2l(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def is_lod1(name):
    return name.endswith('_Low1') or 'LOD1' in name or '_Low1' in name

def setup_scene(size):
    sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = eng; break
        except TypeError as e:
            print('engine fail', e)
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
    except Exception as e:
        print('view transform', e)
    try:
        sc.eevee.taa_render_samples = 32
    except Exception: pass
    try:
        sc.render.filter_size = 1.0
    except Exception: pass
    # world: camera sees BG colour, lighting comes from a soft grey ambient
    w = bpy.data.worlds.new('W'); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    lp = nt.nodes.new('ShaderNodeLightPath')
    bgc = nt.nodes.new('ShaderNodeBackground'); bgc.name = 'BGCAM'
    amb = nt.nodes.new('ShaderNodeBackground'); amb.name = 'AMB'
    amb.inputs['Color'].default_value = (1, 1, 1, 1); amb.inputs['Strength'].default_value = 0.55
    mix = nt.nodes.new('ShaderNodeMixShader')
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(amb.outputs[0], mix.inputs[1]); nt.links.new(bgc.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    sc.world = w
    # key light
    ld = bpy.data.lights.new('Key', 'SUN'); ld.energy = 2.2; ld.angle = math.radians(25)
    lo = bpy.data.objects.new('Key', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))  # from front-right-above
    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'; cd.clip_start = 0.01; cd.clip_end = 500
    co = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(co); sc.camera = co
    return sc, w, co

def set_bg(world, rgb):
    n = world.node_tree.nodes['BGCAM']
    n.inputs['Color'].default_value = (s2l(rgb[0]), s2l(rgb[1]), s2l(rgb[2]), 1)
    n.inputs['Strength'].default_value = 1.0

def flatten_materials():
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                for k, v in (('Roughness', 1.0), ('Specular IOR Level', 0.0), ('Metallic', 0.0), ('Specular', 0.0)):
                    if k in n.inputs: n.inputs[k].default_value = v
            if n.type == 'TEX_IMAGE':
                n.interpolation = 'Closest'

def verts_world(objs):
    out = []
    for o in objs:
        me = o.data; n = len(me.vertices)
        a = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get('co', a)
        a = a.reshape(n, 3)
        M = np.array(o.matrix_world)
        out.append(a @ M[:3, :3].T + M[:3, 3])
    return np.vstack(out)

def tris(o):
    return int(sum(max(0, p.loop_total - 2) for p in o.data.polygons))

def place_camera(cam, V, direction, up_hint, margin=0.08):
    """direction: unit vector from subject to camera. Orthographic fit on verts V."""
    d = Vector(direction).normalized()
    fwd = -d
    up = Vector(up_hint)
    right = fwd.cross(up).normalized()
    up2 = right.cross(fwd).normalized()
    R = Matrix((right, up2, -fwd)).transposed()  # columns = cam axes (x right, y up, z back)
    c = V.mean(axis=0) * 0 + (V.min(axis=0) + V.max(axis=0)) / 2
    rel = V - c
    px = rel @ np.array(right); py = rel @ np.array(up2)
    cx = (px.min() + px.max()) / 2; cy = (py.min() + py.max()) / 2
    w = px.max() - px.min(); h = py.max() - py.min()
    span = max(w, h, 1e-3)
    center = Vector(c) + right * cx + up2 * cy
    cam.matrix_world = Matrix.Translation(center + d * 100.0) @ R.to_4x4()
    cam.data.ortho_scale = span / (1 - 2 * margin)

VIEWS = {
    'front': ((0, -1, 0), (0, 0, 1)),
    'back':  ((0, 1, 0), (0, 0, 1)),
    'left':  ((-1, 0, 0), (0, 0, 1)),
    'top':   ((0, 0, 1), (0, 1, 0)),
}
el = math.radians(25); az = math.radians(45)
VIEWS['3q'] = ((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)), (0, 0, 1))

def black_override():
    m = bpy.data.materials.new('SilBlack'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0, 0, 0, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m

def render(sc, cam, V, view, path, size, sil_mat=None, world=None):
    world = sc.world
    d, up = VIEWS[view]
    place_camera(cam, V, d, up)
    sc.render.resolution_x = sc.render.resolution_y = size
    vl = bpy.context.view_layer
    if sil_mat is not None:
        vl.material_override = sil_mat; set_bg(world, (255, 255, 255))
    else:
        vl.material_override = None; set_bg(world, BG)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

os.makedirs(CACHE, exist_ok=True)
files = sorted(f for f in os.listdir(MESHES) if f.lower().endswith('.fbx') and f.startswith('FMS_Garden_'))
if FILTER: files = [f for f in files if any(x in f for x in FILTER)]
errors = {}
for f in files:
    name = f[:-4]
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(MESHES, f))
        sc, world, cam = setup_scene(512)
        flatten_materials()
        sil = black_override()
        meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        bpy.context.view_layer.update()
        lod0 = [o for o in meshes if not is_lod1(o.name)]
        lod1 = [o for o in meshes if is_lod1(o.name)]
        od = os.path.join(CACHE, name); os.makedirs(od, exist_ok=True)
        def show(sel):
            for o in meshes:
                o.hide_render = o not in sel
        meta = {'file': f, 'nodes': []}
        for o in meshes:
            V = verts_world([o])
            meta['nodes'].append({'node': o.name, 'is_lod1': is_lod1(o.name), 'tris': tris(o),
                                  'bbox': [round(float(x), 4) for x in (V.max(0) - V.min(0))],
                                  'min': [round(float(x), 4) for x in V.min(0)], 'max': [round(float(x), 4) for x in V.max(0)]})
        show(lod0); V0 = verts_world(lod0)
        for v in ('front', 'back', 'left', 'top', '3q'):
            render(sc, cam, V0, v, os.path.join(od, f'{v}.png'), 512)
        render(sc, cam, V0, '3q', os.path.join(od, '3q_sil.png'), 512, sil, world)
        if lod1:
            # common framing for the LOD0/LOD1 pair: fit on union
            Vu = np.vstack([V0, verts_world(lod1)])
            for tag, sel in (('lod0', lod0), ('lod1', lod1)):
                show(sel)
                for v in ('3q', 'front'):
                    render(sc, cam, Vu, v, os.path.join(od, f'{tag}_{v}.png'), 1024)
        meta['lod1'] = bool(lod1)
        with open(os.path.join(od, 'meta.json'), 'w') as fh: json.dump(meta, fh, indent=1)
        print('OK', name, len(lod0), len(lod1))
    except Exception as e:
        import traceback; traceback.print_exc()
        errors[name] = repr(e); print('FAIL', name, e)
with open(os.path.join(CACHE, 'errors_%d.json' % len(files)), 'w') as fh: json.dump(errors, fh)
