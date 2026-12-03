# Re-renders the single pack preview of FMS_Workshop_STA_11 from its library .blend (door stored open, LOD1 hidden).
# Headless: blender --background --factory-startup --python render_preview.py [-- <out.png>]
import bpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '_common'))
import station_render

NAME = 'FMS_Workshop_STA_11'
VIEW = (0.48, -1.0, 0.40)                # camera on the +X side like the reference (keep equal to PREVIEW in build_smoker.py)
ART = HERE.parents[3] / 'art' / 'Farm_Processing'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else str(ART / 'Previews' / (NAME + '_Preview.png'))
objs = station_render.load_library(str(ART / 'Blend' / (NAME + '.blend')), NAME)
station_render.preview(objs, OUT, view=VIEW, fill_h=0.88, fill_w=0.78, sun_e=3.4)
print('preview', OUT)
