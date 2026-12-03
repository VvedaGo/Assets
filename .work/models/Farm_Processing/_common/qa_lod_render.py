# qa_lod_render.py - close-up crops of the places where a LOD1 usually breaks (colour borders, perforation, bands).
# Headless: blender --background --factory-startup --python qa_lod_render.py -- <art dir> <out dir> [<old art dir>]
#   <old art dir> (optional): art folder with FBX files carrying the previous LOD1, shown for comparison.
import bpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import station_render

args = sys.argv[sys.argv.index('--') + 1:]
ART, OUT = Path(args[0]), Path(args[1]); OLD = Path(args[2]) if len(args) > 2 else None
OUT.mkdir(parents=True, exist_ok=True)
V02, V05, V10 = (-0.30, -1.0, 0.40), (-0.36, -1.0, 0.42), (-0.62, -1.0, 0.46)
CROPS = [  # id, station, view, target, ortho width (m)
    ('02_mould', '02', V02, (-0.07, 0.0, 0.70), 0.46), ('02_pail', '02', V02, (-0.07, -0.37, 0.13), 0.34),
    ('02_lever', '02', V02, (0.30, 0.0, 0.92), 0.70), ('05_jug', '05', V05, (0.02, -0.60, 0.19), 0.44),
    ('05_basket', '05', V05, (0.0, -0.10, 0.80), 0.74), ('05_handle', '05', V05, (0.0, 0.0, 1.36), 0.80),
    ('10_chamber', '10', V10, (0.05, -0.05, 0.76), 0.66), ('10_bottle', '10', V10, (0.02, -0.38, 0.23), 0.52),
    ('10_hopper', '10', V10, (-0.30, 0.0, 1.02), 0.86), ('10_cakes', '10', V10, (0.45, -0.20, 0.36), 0.74)]
variants = [('lod0', ART, False), ('lod1', ART, True)] + ([('old', OLD, True)] if OLD else [])
for tag, root, lod in variants:
    for cid, n, view, target, width in CROPS:
        objs = station_render.load_fbx(str(root / 'Meshes' / f'FMS_Workshop_STA_{n}.fbx'), lod=lod)
        station_render.preview(objs, str(OUT / f'{cid}_{tag}.png'), view=view, size=(460, 460), transparent=True, ortho=width, target=target)
