"""Generate a separate garage with a hollow post, wall pocket and a linked support."""
from base64 import b64decode
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json

import manifold3d as mf
import numpy as np
import trimesh

from post import (BASE, HERE, ROOT, X, Y, Z, WINDOWS, NAME, SECTION, NOMINAL, SOURCE, BEARING,
                  HEAD, JOINT, BASE_NODE, LINK, SEGMENT, nodes)
from accepted_utilities import PAYLOAD
import build as cad

FOCUS = {NAME: ('west-post', '#ce297c'), 'BWI': ('bwi', '#1975bf'),
         'B-1A': ('b1a', '#e87225'), 'B-2': ('b2', '#079572')}


def solid(data):
    xyz = np.frombuffer(b64decode(data['p']), '<i4').reshape(-1, 3) * (cad.MESH_QUANTUM / 25.4)
    faces = np.frombuffer(b64decode(data['i']), f'<u{data["w"]}').reshape(-1, 3)
    obj = mf.Manifold(mf.Mesh64(xyz, faces.astype(np.uint64)))
    assert obj.status() == mf.Error.NoError and obj.volume() > 0
    return obj


def make_post(openscad, meshes):
    spec = dict(axis=[X, Y], bearing=BEARING, width=SECTION.b, wall=NOMINAL)
    scad = '\n'.join(f'{k} = {json.dumps(v)};' for k,v in spec.items())+'\n'+(HERE/'post.scad').read_text()
    post = cad.Part(NAME, 'west-post', 'post', FOCUS[NAME][1])
    with TemporaryDirectory() as temp:
        path = Path(temp)/'west-post.scad'
        path.write_text(scad)
        piece = cad.export_stl(openscad, path, path.with_suffix('.stl'), post)
    meshes[NAME] = cad.pack_mesh(post, piece)
    meshes[NAME]['member'] = dict(section=SECTION.name + ' · trial', classification='unassigned')
    half = SECTION.b/2
    position = (X-half, Y-half, 0)
    box = mf.Manifold.cube((SECTION.b, SECTION.d, BEARING)).translate(position)
    wall = solid(meshes['Walls'])
    pocket = wall - box
    assert abs(wall.volume()-pocket.volume()-box.volume()) < .001
    mesh = pocket.to_mesh64()
    wall_mm = trimesh.Trimesh(mesh.vert_properties[:,:3]*25.4, mesh.tri_verts, process=False)
    meshes['Walls'] = cad.pack_mesh(next(p for p in cad.PARTS if p.name=='Walls'), wall_mm)
    # Re-read the actual quantized meshes used in the browser.
    tube = solid(meshes[NAME])
    assert np.allclose(tube.bounding_box(), box.bounding_box())
    assert 0 < tube.volume() < box.volume()/2
    for key in ('Walls', 'Glazing', 'LATHE envelope', 'D1', 'BWI', 'B-1A'):
        other = solid(meshes[key])
        assert abs((tube ^ other).volume()) < .001, key
        if key in ('BWI', 'B-1A'):
            assert tube.min_gap(other, 1) < .001
    assert abs(tube.min_gap(solid(meshes['LATHE envelope']), 10)-1.75) < .001


def geometry():
    g = deepcopy(SOURCE)
    g['status'] = 'West wall post study. Beam crossings and support details remain unresolved.'
    g['frame_version'] += '-west-post'
    g['nodes'].update(nodes())
    g['segments'].append(SEGMENT)
    g['links'].append(LINK)
    g['sections'][NAME] = SECTION.name
    g['members'][NAME] = dict(start=[X,Y,0], end=[X,Y,BEARING], family='HSS',
                              width=SECTION.b, depth=SECTION.d, nominal_wall_in=NOMINAL)
    g['west_post'] = dict(station='J078', joint=JOINT, member=NAME, bearing=HEAD, floor=BASE_NODE,
        windows_in=WINDOWS, section_status='assumed for study', base_intent='embedded in concrete below floor',
        embedment_in=None, footing_dimensions_in=None, rotational_stiffness=None,
        model_cutoff_z_in=0, analysis_base='translations held, rotations free at floor',
        head='bending released at underside, rigid offset to shared axes', lateral_system_credit=False)
    return g


def generate(openscad, output):
    page = (BASE/'garage-3d.html').read_text()
    payload = PAYLOAD.search(page)
    quantum, view, data = payload.groups()
    assert float(quantum) == cad.MESH_QUANTUM
    view, meshes = json.loads(view), json.loads(data)
    make_post(openscad, meshes)
    g = geometry()
    assert set(g['members']) == {k for k,v in meshes.items() if 'member' in v}
    for name, item in meshes.items():
        if name in FOCUS:
            item['category'], item['color'] = FOCUS[name]
        # No inherited analysis values attached to a changed structure.
        if 'member' in item:
            item['member'].pop('dcr', None)
            item['member'].pop('combo', None)
            item.pop('colors', None)
    view.update(title='West wall post', sub='J078 · Single post study',
                dims='Trial 4 in square tube under BWI and B-1A. The 3D model stops at floor level.',
                models=[dict(label='Accepted model', href='../'+BASE.name+'/garage-3d.html')],
                hasResults=False, postAxis=[X,Y,Z+6], bearing=BEARING)
    fields = f'const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};'
    page = page[:payload.start()]+fields.replace('</','<\\/')+page[payload.end()-len('</script>'):]
    def replace(old, new):
        nonlocal page
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    replace('<title>Garage renovation</title>', '<title>West wall post · Garage study</title>')
    replace('    </header>', '    </header>\n'+(HERE/'viewer.html').read_text().rstrip())
    items = [dict(id=key, label=name) for name,(key,_) in FOCUS.items()]
    replace('  const GROUPS = [', '  const GROUPS = [\n    '+json.dumps(
        dict(id='post',name='Post and loft beams',items=items))+',')
    replace('      positionJointMarkers();','      drawPost();\n      locatePost();\n      positionJointMarkers();')
    replace('    const solid = hits.find', """    if ($('post-overlay').checked && !measuring) {
      const hit = hits.find(h => postItems.includes(h.object.userData.item) && h.object.userData.item.mode === 'on');
      if (hit) return hit;
    }
    const solid = hits.find""")
    replace('  resize(); applyTheme();', (HERE/'viewer.js').read_text()+'\n  resize(); applyTheme();')
    replace("applyCut(); setView(VIEW.initialCamera ?? 'iso');\n})();", "applyCut(); postView('whole');\n})();")
    replace('        <select id="color">', '        <select id="color" disabled>')
    replace('value="white">White', 'value="white">Post and beams')
    # Keep local review independent of a network connection or an extra server root.
    vendor = ROOT/'render/20260926.01-backyard-walkthrough/vendor'
    license_text = (vendor/'LICENSE-three').read_text()
    core = (ROOT/'src/structural-analysis-v6/vendor/three.min.js').read_text()
    orbit = (vendor/'jsm/controls/OrbitControls.js').read_text()
    orbit = orbit.replace('import {','const {',1).replace("} from 'three';",'} = THREE;',1)
    orbit = orbit.replace('export { OrbitControls, MapControls };','THREE.OrbitControls = OrbitControls;')
    assert 'THREE.OrbitControls =' in orbit
    cdn = 'https://cdn.jsdelivr.net/npm/three@0.147.0/'
    replace(f'<script src="{cdn}build/three.min.js"></script>', f'<script>/*{license_text}*/\n{core}\n</script>')
    replace(f'<script src="{cdn}examples/js/controls/OrbitControls.js"></script>',
            '<script>(() => {\n'+orbit+'\n})();</script>')
    output.mkdir(parents=True, exist_ok=True)
    (output/'garage-3d.html').write_text('\n'.join(line.rstrip() for line in page.splitlines())+'\n')
    (output/'geometry.json').write_text(json.dumps(g, indent=2, allow_nan=False)+'\n')
    print('Verified bearing, wall pocket and equipment clearances.', output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--openscad', default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    parser.add_argument('--output', type=Path, default=ROOT/'viz'/HERE.name)
    args = parser.parse_args()
    generate(args.openscad, args.output)
