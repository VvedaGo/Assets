# qa_render.py - QA views of the three presses (transparent background; qa_sheets.py composes the sheets).
# Headless: blender --background --factory-startup --python qa_render.py -- <art dir> <out dir> [before]
import bpy, sys, os
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import station_render

args = sys.argv[sys.argv.index('--') + 1:]
ART, OUT = Path(args[0]), Path(args[1]); before = 'before' in args[2:]
OUT.mkdir(parents=True, exist_ok=True)
AFTER = {'02': (-0.30, -1.0, 0.40), '05': (-0.36, -1.0, 0.42), '10': (-0.62, -1.0, 0.46)}
BEFORE = {'02': (-0.36, -1.0, 0.30), '05': (-0.36, -1.0, 0.36), '10': (-0.42, -1.0, 0.40)}
for n in ('02', '05', '10'):
    name = f'FMS_Workshop_STA_{n}'; v34 = (BEFORE if before else AFTER)[n]
    for lod in ((False,) if before else (False, True)):
        tex = str(ART / 'Textures' / f'T_FarmProcessing_STA{n}_BaseColor.png')
        views = [('34', v34), ('front', (0, -1, 0)), ('side', (-1, 0, 0))] if not lod else [('34', v34)]
        for tag, view in views:
            objs = (station_render.load_fbx(str(ART / 'Meshes' / (name + '.fbx'))) if lod
                    else station_render.load_library(str(ART / 'Blend' / (name + '.blend')), name, texture=tex))
            suffix = tag + ('_lod1' if lod else '')
            station_render.preview(objs, str(OUT / f'{n}_{suffix}.png'), view=view, size=(800, 800), transparent=True,
                                   ortho=2.15, target=(0, -0.06, 0.78))
