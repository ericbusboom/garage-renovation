"""North loft cutaway from the accepted W12 display. Coordinates in garage inches."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIZ = HERE.parents[1] / 'viz'
BASE = VIZ / '20261212.01-accepted-w12'
OUT = VIZ / HERE.name
OUT.mkdir(exist_ok=True)
source = (BASE / 'garage-3d.html').read_text()
geom = json.loads((BASE / 'geometry.json').read_text())
members = geom['members']
meshes = json.JSONDecoder().raw_decode(source.split('const MESHES=')[1])[0]
doors = geom['north_doors']
joist = 'loft bay 3 joist 6'
assert members[joist]['start'][0] == 58.0625
assert members['B-N']['start'][1] - members['B-2']['start'][1] == 83
assert (doors['upper_left_in'], doors['upper_right_in']) == (42.85, 125.8625)
# Retain the exact post, girder and adjacent seated joist meshes. Omit the roof crane.
parts = {}
for name, part in meshes.items():
    if name in ['B-N', 'B-2', 'R-W4', 'N1', 'N-M', 'BR-NU-1', 'BR-N-2', 'N2', 'W4', 'W3']:
        kind = 'frame'
    elif name.startswith('loft bay 3 joist ') and name.split()[4] != '6':
        kind = 'wood' if 'seat' not in name else 'seats'
    else:
        continue
    parts[name] = dict(kind=kind, **{key: part[key] for key in ('p','i','w')})
assert joist not in parts and not any('joist 6 ' in k for k in parts)
manifest = dict(source=BASE.name, status='Kinematic trial only', units='in',
                removed=[joist, joist+' north seat', joist+' south seat'],
                opening=[doors['upper_left_in'], doors['upper_right_in'], 119.25,225.75],
                pivot=[members[joist]['start'][0], members['N1']['start'][1]+2.5-12,119.25],
                trialTube=[6,6,.25], trialPlate=[11,11,.75],
                defaultRadius=50, defaultDiameter=24, baseWidth=9.84, boltPitch=6.69)
vendor = OUT / 'vendor'
if not vendor.exists():
    vendor.symlink_to('../../render/20260926.01-backyard-walkthrough/vendor')
assert (vendor/'three.module.js').is_file()
(OUT/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
page = (HERE/'viewer.html').read_text().replace('/*WORKBENCH*/',source.split('<style>')[1].split('</style>')[0])
page = page.replace('/*GEOMETRY*/', 'const dims='+json.dumps(manifest)+', packed='+json.dumps(parts,separators=(',',':'))+';')
page = page.replace('/*SCENE*/',(HERE/'scene.js').read_text())
(OUT/'garage-3d.html').write_text(page)
print(len(parts), 'accepted components retained')
