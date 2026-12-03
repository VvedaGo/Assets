# safe_publish.py - for the single-item build scripts that were fixed after the independent QA (2026-12-03):
# the atlas PNG must stay byte-identical (several items share one atlas in Unity) and art/ files are swapped atomically.
import bpy, os, shutil
from pathlib import Path

def _stage(art, name):
    d = Path(art) / '.staging' / name; d.mkdir(parents=True, exist_ok=True); return d

def atlas(pc, tex_name, final_path, pal, art, name):
    """pc.atlas_image into the staging folder; the existing art/Textures PNG must be reproduced byte for byte"""
    final = Path(final_path); tmp = _stage(art, name) / final.name
    img = pc.atlas_image(tex_name, str(tmp), pal)
    if not final.is_file() or final.read_bytes() != tmp.read_bytes():
        raise SystemExit(f'{final.name}: the atlas would change - refusing (shared atlases must stay byte-identical)')
    img.filepath_raw = str(final); img.filepath = str(final); img.reload()
    return img

def publish(pc, name, coll, root, mat, img, art, render):
    """export FBX + library .blend + preview into the staging folder, then os.replace them into art/"""
    art = Path(art); stage = _stage(art, name)
    fbx = stage / (name + '.fbx'); blend = stage / (name + '.blend'); png = stage / (name + '_Preview.png')
    pc.export(name, coll, root, str(fbx))
    pc.save_lib(str(blend), coll, mat, img)
    render(str(png))
    tex = Path(bpy.path.abspath(img.filepath)); fbm = art / 'Meshes' / (name + '.fbm'); fbm.mkdir(parents=True, exist_ok=True)
    if not (fbm / tex.name).is_file() or (fbm / tex.name).read_bytes() != tex.read_bytes():
        raise SystemExit(f'{name}: the .fbm texture differs from art/Textures - refusing')
    for src, dst in ((fbx, art / 'Meshes' / (name + '.fbx')), (blend, art / 'Blend' / (name + '.blend')),
                     (png, art / 'Previews' / (name + '_Preview.png'))):
        os.replace(src, dst); print('published', dst)
    shutil.rmtree(stage, ignore_errors=True)
    try: os.rmdir(art / '.staging')
    except OSError: pass
    return str(art / 'Meshes' / (name + '.fbx'))
