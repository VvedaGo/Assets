# station_render.py - the pack preview look (1280x800, #c7ccd3 backdrop, sun + fill + soft ambient, Standard view).
# preview() renders the objects of the current window scene; temporary camera/lights/world are removed afterwards.
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

BG_HEX = (0xc7, 0xcc, 0xd3)
VIEW_34 = (-0.36, -1.0, 0.40)

def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def load_fbx(fbx, lod=True):
    """empty file -> import an exported FBX and show only its LOD1 (*_Low1) or only its LOD0 meshes"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    objs = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        o.hide_render = o.name.endswith('_Low1') != lod
        if not o.hide_render:
            objs.append(o)
            for m in o.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE': n.interpolation = 'Closest'
    bpy.context.view_layer.update()
    return objs

def load_library(blend, name, texture=None):
    """empty file -> append the asset collection from a library .blend; returns its meshes"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == name]
    coll = dst.collections[0]; bpy.context.window.scene.collection.children.link(coll)
    if texture:
        for img in bpy.data.images:
            if img.name.startswith('T_'): img.filepath = texture; img.reload()
    objs = []
    for o in coll.objects:
        if o.type != 'MESH': continue
        want = not o.name.endswith('_Low1')
        o.hide_render = not want
        if want: objs.append(o)
    bpy.context.view_layer.update()
    return objs

def preview(objs, out, view=VIEW_34, lens=70, fill_h=0.88, fill_w=0.80, size=(1280, 800), transparent=False,
            ortho=None, target=None, sun_e=3.2):
    """view = direction from the target towards the camera. ortho = (scale_m) renders orthographically at a fixed scale
    (same px/m for every station) with `target` in the frame centre; otherwise the model is auto-fitted."""
    sc = bpy.context.window.scene; r = sc.render
    try: r.engine = 'BLENDER_EEVEE'
    except TypeError: r.engine = 'BLENDER_EEVEE_NEXT'
    r.resolution_x, r.resolution_y, r.resolution_percentage = size[0], size[1], 100
    r.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('TMP_World'); w.use_nodes = True
    nt = w.node_tree
    outn = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (_lin(BG_HEX[0]), _lin(BG_HEX[1]), _lin(BG_HEX[2]), 1)
    amb = nt.nodes.new('ShaderNodeBackground')
    amb.inputs['Color'].default_value = (0.82, 0.86, 0.95, 1); amb.inputs['Strength'].default_value = 0.45
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(amb.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs['Surface'])
    old_world, old_cam = sc.world, sc.camera; sc.world = w
    temp = []
    def sun(name, rot, e, shadow=True, ang=10):
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = e; ld.angle = math.radians(ang); ld.use_shadow = shadow
        ob = bpy.data.objects.new(name, ld); ob.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(ob); temp.append(ob); return ob
    sun('TMP_Sun', (45, 0, -30), sun_e); sun('TMP_Fill', (70, 0, 160), 0.9, shadow=False)
    cd = bpy.data.cameras.new('TMP_Cam'); cd.lens = lens
    cam = bpy.data.objects.new('TMP_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; temp.append(cam)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    t = Vector(target) if target else (lo + hi) / 2
    d_ = Vector(view).normalized()
    def place(d):
        cam.location = t + d_ * d
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        xs = [world_to_camera_view(sc, cam, p) for p in pts]
        return min(p.x for p in xs), max(p.x for p in xs), min(p.y for p in xs), max(p.y for p in xs)
    cd.shift_x = cd.shift_y = 0.0
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho; place(10.0)
    else:
        d = 6.0
        for _ in range(25):
            x0, x1, y0, y1 = place(d); d *= max((x1 - x0) / fill_w, (y1 - y0) / fill_h)
        x0, x1, y0, y1 = place(d)
        cd.shift_x = (x0 + x1) / 2 - 0.5; cd.shift_y = ((y0 + y1) / 2 - 0.5) * (size[1] / size[0])
        x0, x1, y0, y1 = place(d)
        print('frame x', round(x0, 3), round(x1, 3), 'y', round(y0, 3), round(y1, 3))
    r.filepath = out; r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    bpy.ops.render.render(write_still=True, scene=sc.name)
    for ob in temp:
        dat = ob.data; bpy.data.objects.remove(ob, do_unlink=True)
        (bpy.data.cameras if isinstance(dat, bpy.types.Camera) else bpy.data.lights).remove(dat)
    sc.world, sc.camera = old_world, old_cam; bpy.data.worlds.remove(w)
