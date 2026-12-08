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


def roof_profiles(frame, pairs):
    nodes, _, rise = concept.geometry()
    fascia, soffit, lip = concept.scad_dimensions('roofs.scad', ('fascia_depth', 'soffit_overhang', 'fascia_thickness'))
    post_half, = concept.scad_dimensions('walls.scad', ('post_half',))
    sw, ne = nodes['SW'], nodes['NE']
    overhang = soffit + lip + post_half
    west, south = sw[:2] - overhang
    east, north = ne[:2] + overhang
    run = (north-south)/2
    eave = max(concept.roof_beam_top(frame,n) for n in ('R-W3','R-W4','E.top','W.top')) + fascia
    profiles = []
    for s, n in pairs:
        x, y0, z0 = frame.xyz(s)
        y1 = frame.xyz(n)[1]
        shoulder = min(x-west,east-x,run)
        mid = (y0+y1)/2
        stations = sorted({y0, y1, mid, south+shoulder, north-shoulder})
        stations = [y for y in stations if y0 <= y <= y1]
        profiles.append((x,z0,[[y,eave + rise*min(shoulder,y-south,north-y)/run] for y in stations]))
    return profiles


def simple_trusses(profiles):
    out = []
    for x,z0,profile in [*profiles[1:3], *profiles[-3:-1]]:
        bottom = [[x,y,z0+1] for y,_ in profile]
        top = [[x,y,z-1.5] for y,z in profile]
        out += [[a,b,2] for chord in (bottom,top) for a,b in zip(chord,chord[1:])]
        out += [[a,b,1.5] for a,b in zip(bottom,top)]
        out += [[bottom[i],top[i+1],1.5] if i < (len(top)-1)/2 else [top[i],bottom[i+1],1.5]
                for i in range(len(top)-1)]
    return out


def write_model(path):
    results = json.loads((HERE / 'comparison.json').read_text())
    rafter = results['tapered_rafters']['typical']
    frame, _, info = lean_to_rafters.build()
    ends = rafter['depth_in'][0]
    profile = rafter['profile']
    profiles = roof_profiles(frame, cap_bearing_pairs(frame))
    rafters = [[x,[[y,z-.5] for y,z in points]] for x,_,points in profiles]
    data = dict(end_depth=ends, flange_width=profile['flange_width'],
                flange_thickness=profile['flange_t'], web_thickness=profile['web_t'],
                rafters=rafters, truss_members=simple_trusses(profiles),
                frame_members=frame_data(frame,info['cuts']))
    definitions = '\n'.join(f'{k} = {json.dumps(v)};' for k,v in data.items())
    modules = [(SOURCE/name).read_text() for name in ('frame.scad','walls.scad','roofs.scad')]
    path.write_text('\n'.join([definitions,*modules,(HERE/'roof-framing.scad').read_text()]))
    x, points = rafters[len(rafters)//2]
    bottom = points[0][1] - ends
    mid = points[len(points)//2]
    return [dict(text='4 in. at the bearing', point=[v*25.4 for v in (x,*points[-1])]),
            dict(text=f'{mid[1]-bottom:.1f} in. at the center', point=[v*25.4 for v in (x,*mid)])]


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
    labels = write_model(model)
    parts=[]
    for part in PARTS:
        path=out/f'{part.kind}.stl'
        export_stl(args.openscad,model,path,part)
        parts.append(dict(name=part.name,option=part.category,color=part.color,stl=b64encode(path.read_bytes()).decode('ascii')))
    html=(HERE/'roof-view.html.in').read_text().replace('/*DATA*/',json.dumps(dict(parts=parts, context=context_meshes(), rafterLabels=labels)))
    (out/'garage-3d.html').write_text(html)


if __name__ == '__main__':
    main()
