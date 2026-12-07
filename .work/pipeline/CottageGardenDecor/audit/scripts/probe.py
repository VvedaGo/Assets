import bpy,sys
sys.dont_write_bytecode=True
f=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=f)
for o in bpy.data.objects:
    print("OBJ",o.name,o.type,o.parent.name if o.parent else None,tuple(round(x,2) for x in o.dimensions), len(o.data.polygons) if o.type=='MESH' else '', [m.name for m in o.data.materials] if o.type=='MESH' else '')
print("ENG",[i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
from mathutils import Vector
for o in bpy.data.objects:
    if o.type=='EMPTY': print("EMPTY",o.name,o.rotation_euler[:],o.scale[:],o.matrix_world.to_euler()); continue
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    print("WB",o.name,[round(min(p[i] for p in pts),2) for i in range(3)],[round(max(p[i] for p in pts),2) for i in range(3)])
