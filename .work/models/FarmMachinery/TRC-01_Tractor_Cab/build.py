# TRC-01 Tractor_Cab (FMS_Mach_Tractor_Cab) - FarmMachinery pack, deep rework 2026-12-03 (REWORK_LITE.md).
# One command builds LOD0 and LOD1:
#   blender --background --factory-startup --python build.py -- build|export
#   build  = geometry + printed checks + check renders to %TEMP%/farmmachinery_check/TRC-01/
#   export = build + FBX (with *_Low1 nodes) + collection-only .blend + preview + FBX re-import verify
# Geometry in UNITY coordinates (x right, y up, z forward). Root on the ground at the footprint centre.
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_common'))
from fm_common import *

ID, NAME = 'TRC-01', PREFIX + 'Tractor_Cab'
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'build'
CHECK_DIR = os.path.join(os.environ.get('TEMP', '.'), 'farmmachinery_check', ID)

from fm_tractor import *


# ---------------- model ----------------
def specs(lod):
    py, pz = LINK_PIV
    out = [PartSpec(body_part(lod))]
    out.append(PartSpec(linkage_part(lod), (0, py, pz)))
    out.append(PartSpec(door_part(lod), DOOR_PIV))
    if not lod:
        out.append(PartSpec(body_glass(), (0, 0, 0), glass=True))
        out.append(PartSpec(door_glass(), DOOR_PIV, glass=True))
    out.append(PartSpec(steering_wheel(lod), STEER_HUB))
    out.append(PartSpec(beacon_part(lod), BEACON))
    out.append(PartSpec(toplink_part(lod), TOPLINK_PIV))
    for tag, s in (('L', -1), ('R', 1)):
        P, piv = piston(s, tag, 'Cyl', lod); out.append(PartSpec(P, piv))
        P, piv = piston(s, tag, 'Rod', lod); out.append(PartSpec(P, piv, parent='Linkage_Rear' if not lod else None))
    for tag, s in (('FL', -1), ('FR', 1)):
        c = (s * WF['x'], WF['y'], WF['z'])
        out.append(PartSpec(steer_part(s, tag, lod), c))
        P, c = wheel_part('Wheel_' + tag, WF, s, lod); out.append(PartSpec(P, c, parent=None if lod else 'Steer_' + tag))
    for tag, s in (('RL', -1), ('RR', 1)):
        P, c = wheel_part('Wheel_' + tag, WR, s, lod); out.append(PartSpec(P, c))
    return out


EMPTIES = [('Link3P_Rear', 'Linkage_Rear', V(0, LINK_PIN[1], LINK_PIN[2])), ('PTO_Rear', None, V(0, *PTO)),
           ('Hitch_Rear', None, V(0, *HITCH)), ('Seat', None, V(*SEAT))]

m = assemble(NAME, specs(0), specs(1), EMPTIES)
report(m, budget=11000)
print('== travel')
for tag in ('FL', 'FR'):
    travel_check(m, 'Steer_' + tag, (0, 1, 0), (-30, -15, 15, 30), ['Body'], 'steering')
travel_check(m, 'Door_L', (0, 1, 0), (10, 25, 45, 70, 85), ['Body', 'Body_Glass'], 'open')
travel_check(m, 'Linkage_Rear', (1, 0, 0), (-10, 10, 20, 28), ['Body', 'Wheel_RL', 'Wheel_RR'], 'lift')
os.makedirs(CHECK_DIR, exist_ok=True)
check_renders(m, CHECK_DIR, ID)
if MODE == 'export':
    export(m)
