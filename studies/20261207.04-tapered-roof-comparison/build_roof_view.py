"""Export the actual study geometry for the roof-only 3D viewer."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import re
import shutil
import sys

from compare import HERE, cap_bearing_pairs, concept, lean_to_rafters

SOURCE = HERE.parents[1] / 'src' / 'garage-openscad'
sys.path.insert(0, str(SOURCE))
from build import Part, export_stl, frame_data

PARTS = [
    Part('Tapered webs', 'rafters', 'webs', '#287a99'),
    Part('Rafter flanges', 'rafters', 'flanges', '#263d53'),
    Part('Simple tapered trusses', 'trusses', 'trusses', '#287a99'),
    Part('Upper roof skin', 'skin', 'skin', '#536575'),
    Part('East lean-to', 'context', 'lean-to', '#454e58'),
]


def simple_trusses(frame, pairs):
    nodes, _, rise = concept.geometry()
    fascia, soffit, lip = concept.scad_dimensions('roofs.scad', ('fascia_depth', 'soffit_overhang', 'fascia_thickness'))
    post_half, = concept.scad_dimensions('walls.scad', ('post_half',))
    sw, ne = nodes['SW'], nodes['NE']
    overhang = soffit + lip + post_half
    west, south = sw[:2] - overhang
    east, north = ne[:2] + overhang
    run = (north-south)/2
    eave = max(concept.roof_beam_top(frame,n) for n in ('R-W3','R-W4','E.top','W.top')) + fascia
    out = []
    for s, n in [*pairs[1:3], *pairs[-3:-1]]:
        x, y0, z0 = frame.xyz(s)
        y1 = frame.xyz(n)[1]
        shoulder = min(x-west,east-x,run)
        mid = (y0+y1)/2
        stations = sorted({y0, y1, mid, south+shoulder, north-shoulder})
        stations = [y for y in stations if y0 <= y <= y1]
        bottom = [[x,y,z0+1] for y in stations]
        top = [[x,y,eave + rise*min(shoulder,y-south,north-y)/run-1.5] for y in stations]
        out += [[a,b,2] for chord in (bottom,top) for a,b in zip(chord,chord[1:])]
        out += [[a,b,1.5] for a,b in zip(bottom,top)]
        out += [[bottom[i],top[i+1],1.5] if i < (len(stations)-1)/2 else [top[i],bottom[i+1],1.5]
                for i in range(len(stations)-1)]
    return out


def write_model(path):
    results = json.loads((HERE / 'comparison.json').read_text())
    rafter = results['tapered_rafters']['typical']
    frame, _, info = lean_to_rafters.build()
    ends, middle = rafter['depth_in']
    profile = rafter['profile']
    roof_ends = []
    pairs = cap_bearing_pairs(frame)
    for south, north in pairs:
        a, b = frame.xyz(south), frame.xyz(north)
        roof_ends.append([a[0], a[1], b[1], a[2]])
    data = dict(end_depth=ends, mid_depth=middle, flange_width=profile['flange_width'],
                flange_thickness=profile['flange_t'], web_thickness=profile['web_t'],
                rafters=roof_ends, truss_members=simple_trusses(frame,pairs),
                frame_members=frame_data(frame,info['cuts']))
    definitions = '\n'.join(f'{k} = {json.dumps(v)};' for k,v in data.items())
    modules = [(SOURCE/name).read_text() for name in ('frame.scad','walls.scad','roofs.scad')]
    path.write_text('\n'.join([definitions,*modules,(HERE/'roof-framing.scad').read_text()]))


def context_meshes():
    release = HERE.parents[1]/'viz'/'20261207.02-openscad-garage'/'garage-3d.html'
    data = re.search(r'const MESHES=(.*?);</script>',release.read_text(),re.S)[1]
    available = json.loads(data)
    return {name:item for name,item in available.items()
            if (item['category'] in {'frame','walls','doors','floors'} or name == 'Solar roof')
            and not name.startswith('RF @') and name not in {'R-W3','Stairwell mural'}}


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
    html=(HERE/'roof-view.html').read_text().replace('/*DATA*/',json.dumps(dict(parts=parts, context=context_meshes())))
    (out/'garage-3d.html').write_text(html)


if __name__ == '__main__':
    main()
