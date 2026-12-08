"""Export the actual study geometry for the roof-only 3D viewer."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import shutil
import sys

from compare import HERE, cap_bearing_pairs, concept, lean_to_rafters

SOURCE = HERE.parents[1] / 'src' / 'garage-openscad'
sys.path.insert(0, str(SOURCE))
from build import Part, export_stl

PARTS = [
    Part('Tapered webs', 'rafters', 'webs', '#287a99'),
    Part('Rafter flanges', 'rafters', 'flanges', '#263d53'),
    Part('Hip chords and webs', 'hips', 'hips', '#287a99'),
    Part('Ridge, perimeter and ties', 'hips', 'ties', '#b56532'),
]


def write_model(path):
    results = json.loads((HERE / 'comparison.json').read_text())
    rafter = results['tapered_rafters']['typical']
    selected = next(r for r in results['hip_trusses'] if r['worst'][0]['utilisation'] <= 1)
    frame, _, _ = lean_to_rafters.build()
    nodes, _, _ = concept.geometry()
    ends, middle = rafter['depth_in']
    profile = rafter['profile']
    roof_ends = []
    for south, north in cap_bearing_pairs(frame):
        a, b = frame.xyz(south), frame.xyz(north)
        roof_ends.append([a[0], a[1], b[1], a[2]])
    hips = {frozenset((corner+top, ridge+end)) for corner, ridge in concept.HIP_PAIRS
            for top, end in [('+','+'), ('',''), ('','+')]}
    hip_width = lean_to_rafters.T.section(selected['primary_size']).b
    hip_members = []
    for a,b in concept.roof_bars():
        is_hip = frozenset((a,b)) in hips
        hip_members.append([nodes[a].tolist(), nodes[b].tolist(), hip_width if is_hip else 2, 'hips' if is_hip else 'ties'])
    data = dict(end_depth=ends, mid_depth=middle, flange_width=profile['flange_width'],
                flange_thickness=profile['flange_t'], web_thickness=profile['web_t'],
                rafters=roof_ends, hip_members=hip_members)
    definitions = '\n'.join(f'{k} = {json.dumps(v)};' for k,v in data.items())
    path.write_text(definitions + '\n' + (SOURCE/'frame.scad').read_text() + '\n' + (HERE/'roof-framing.scad').read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--openscad', default=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    model=out/'roof-framing.scad'
    write_model(model)
    parts=[]
    for part in PARTS:
        path=out/f'{part.kind}.stl'
        export_stl(args.openscad,model,path,part)
        parts.append(dict(name=part.name,option=part.category,color=part.color,stl=b64encode(path.read_bytes()).decode('ascii')))
    html=(HERE/'roof-view.html').read_text().replace('/*DATA*/',json.dumps(parts))
    (out/'garage-3d.html').write_text(html)


if __name__ == '__main__':
    main()
