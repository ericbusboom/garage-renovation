"""Build OpenSCAD geometry and a three.js viewer for the current garage."""
from __future__ import annotations

import argparse
from base64 import b64encode
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
from posixpath import relpath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
import numpy as np
import trimesh

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE.parent / 'structural-analysis-v6'))

import existing
import frame as structural_frame
import lean_to_rafters
import moment_frames
import sections
import solid_view
import viewer as structural_viewer
import visualize

# glTF uses metres and Y up. Keep the original southwest origin.
STL_TO_GLTF = np.array([[.001, 0, 0, 0], [0, 0, .001, 0], [0, -.001, 0, 0], [0, 0, 0, 1]])
MURAL = SOURCE.parents[1] / 'data' / 'images' / 'rivera-north-main-scene.jpg'
MODEL_VIEWS = SOURCE.parents[1] / 'viz' / 'assembly-models.json'
MESH_QUANTUM = .01  # millimetres, stored as int32 at building scale


@dataclass(frozen=True)
class Part:
    name: str
    category: str
    kind: str
    color: str
    opacity: float = 1
    piece: str = ''


PARTS = [
    Part('Frame', 'frame', 'frame', solid_view.BEAM_WHITE),
    Part('Walls', 'walls', 'walls', '#b7b9b4'),
    Part('Doors', 'doors', 'doors', '#738ea9'),
    Part('Glazing', 'glazing', 'glazing', '#9fc7dc', .37),
    Part('Solar roof', 'roofs', 'roof', '#25282b', piece='solar-roof'),
    Part('Hipped cap and lean-to', 'roofs', 'roof', '#4a4f55', piece='metal-roofs'),
    Part('Fascia and soffit', 'roofs', 'roof', '#fbfbf9', piece='roof-trim'),
    Part('Shed skylight', 'roofs', 'roof', '#9fc7dc', .35, 'skylight'),
    Part('Skylight hip', 'roofs', 'roof', '#87919d', piece='skylight-hip'),
    Part('Loft floor', 'floors', 'floors', '#d8c69f', piece='loft-floor'),
    Part('Ground floor extensions', 'floors', 'floors', '#c6ced3', piece='floor-extensions'),
    Part('Shed concrete pad', 'floors', 'floors', '#8f969c', piece='shed-pad'),
    Part('Stairwell mural', 'walls', 'mural', '#ffffff'),
]


def frame_data(frame, cuts):
    segments = defaultdict(list)
    for member, start, end in frame.segments:
        segments[member].append((start, end))

    rows = []
    for member, pairs in sorted(segments.items()):
        ordered = structural_frame._ordered(frame, pairs)
        start = frame.xyz(ordered[0][0])
        end = frame.xyz(ordered[-1][1])
        # The two door posts terminate under the beam in the display geometry.
        sec = frame.section_of[member]
        if sec.name == 'HSS6X2X1/4':
            end = (*end[:2], 106.5)
        shape = sections.W_SHAPES.get(sec.name, {})
        cut = cuts.get(member)
        profile = [cut['y'], cut['polygon']] if cut else []
        rows.append([member, start, end, sec.family, sec.b, sec.d,
                     shape.get('tf', sec.t), shape.get('tw', 0.25), profile])
    return rows


def display_rows(frame, cuts, added_frame=()):
    rows = {row[0]: row for row in frame_data(frame, cuts)}
    rows.update((row[0], row) for row in added_frame)
    return list(rows.values())


def write_scad(path, frame, cuts, *, added_frame=(), hidden_frame=(), north_door=None,
               southeast=None, steel_fascia=None):
    values = {
        'existing_width': existing.W,
        'existing_length': existing.L,
        'existing_west_thickness': existing.THICK['west'],
        'existing_east_thickness': existing.THICK['east'],
        # The selected garage view models the retained south wall at 5 in.
        'existing_south_thickness': 5,
        'west_openings': existing.openings('west'),
        'east_openings': existing.openings('east'),
        'south_openings': existing.openings('south'),
    }
    data = [f'{key} = {json.dumps(value, allow_nan=False)};' for key, value in values.items()]
    rows = ',\n'.join('    ' + json.dumps(row, allow_nan=False)
                      for row in display_rows(frame, cuts, added_frame))
    data.append(f'frame_members = [\n{rows}\n];')
    data.append(f'frame_hidden = {json.dumps(sorted(hidden_frame))};')
    if steel_fascia is not None:
        data.append(f'steel_fascia = {json.dumps(steel_fascia)};')
    if north_door is not None:
        data.append(f'north_door_trial = {json.dumps(north_door)};')
    if southeast is not None:
        door = southeast['door']
        leaf = [door[key] for key in ('west_jamb', 'east_jamb', 'hinge_y', 'leaf_thickness')]
        data.append(f'southeast_door = {json.dumps(leaf)};')
        data.append(f'southeast_wall_thickness = {southeast["shed"]["wall_thickness"]};')
        if 'west_wall_inset_in' in southeast['shed']:
            data.append(f'shed_west_wall_inset = {southeast["shed"]["west_wall_inset_in"]};')
        data.append(f'southeast_items = {json.dumps(southeast["layout"])};')
    data.append(f'frame_decks = {json.dumps([[d["name"], d["x"], d["y"]] for d in frame.decks])};')
    path.write_text('\n\n'.join([
        f'// Generated by src/garage-openscad/build.py from {frame.path.name}.',
        '\n'.join(data),
        (SOURCE / 'frame.scad').read_text().rstrip(),
        (SOURCE / 'walls.scad').read_text().rstrip(),
        (SOURCE / 'roofs.scad').read_text().rstrip(),
        (SOURCE / 'layout.scad').read_text().rstrip(),
        (SOURCE / 'assembly.scad').read_text(),
    ]))


def run_openscad(openscad, options, model):
    result = subprocess.run([openscad, '--backend=manifold', '--hardwarnings', *options, str(model)],
                            capture_output=True, text=True)
    if result.returncode or re.search(r'^(ERROR|WARNING):', result.stderr, re.MULTILINE):
        raise SystemExit(f'OpenSCAD failed: {options}\n{result.stderr}')
    return result.stdout


def layout_catalogue(openscad, model):
    report = run_openscad(openscad, ['--export-format', 'echo', '-o', '-',
                                    '-D', 'part="catalogue"'], model)
    return [Part(name, group, 'layout', color, opacity, name)
            for name, group, opacity, color in
            (json.loads(line[6:]) for line in report.splitlines() if line.startswith('ECHO: '))]


def export_stl(openscad, model, path, part):
    run_openscad(openscad, ['--export-format', 'binstl', '-D', f'part={json.dumps(part.kind)}',
                           '-D', f'piece={json.dumps(part.piece, ensure_ascii=False)}', '-o', str(path)], model)
    mesh = trimesh.load_mesh(path)
    if mesh.is_empty or not np.isfinite(mesh.vertices).all() or not mesh.is_volume:
        raise SystemExit(f'Empty or invalid OpenSCAD mesh for {part.name}')
    return mesh


def encode(array, dtype):
    return b64encode(np.asarray(array, dtype=dtype).tobytes()).decode('ascii')


def pack_mesh(part, mesh):
    indices = '<u2' if len(mesh.vertices) <= 65536 else '<u4'
    return dict(p=encode(np.rint(mesh.vertices / MESH_QUANTUM), '<i4'),
                i=encode(mesh.faces, indices), w=np.dtype(indices).itemsize,
                category=part.category, color=part.color, opacity=part.opacity)


def frame_results(frame, cuts):
    """Reuse the analysis colors only when the saved result matches the exported frame."""
    try:
        analysis = json.loads((lean_to_rafters.OUT / 'analysis.json').read_text())
        geometry = json.loads((lean_to_rafters.OUT / 'geometry.json').read_text())
    except FileNotFoundError:
        return {}
    current = dict(nodes=frame.nodes, segments=frame.segments, links=frame.links,
                   pinned_ends=frame.pinned_ends, cuts=cuts,
                   sections={member: section.name for member, section in frame.section_of.items()})
    if (analysis['frame_version'] != frame.version or set(analysis['members']) != set(frame.members)
            or any(geometry.get(key) != value for key, value in json.loads(json.dumps(current)).items())):
        print('Saved analysis does not match this frame. Numerical color modes are unavailable.', file=sys.stderr)
        return {}
    return analysis['members']


def pack_frame(openscad, model, frame, results, pool, added_info, hidden_frame, classes):
    parts = [Part(name, 'frame', 'frame',
                  added_info[name]['color'] if name in added_info else solid_view.BEAM_WHITE, piece=name)
             for name in sorted((set(frame.members) - set(hidden_frame)) | added_info.keys())]
    with TemporaryDirectory(prefix='garage-frame-') as temp:
        paths = [Path(temp) / f'{index}.stl' for index in range(len(parts))]
        meshes = list(pool.map(lambda path, part: export_stl(openscad, model, path, part), paths, parts))

    packed = {}
    for part, mesh in zip(parts, meshes):
        member = part.name
        if member in classes:
            classification = classes[member]
        elif member in added_info:
            classification = added_info[member]['classification']
        else:
            classification = moment_frames.classify(frame, member)
        data = pack_mesh(part, mesh)
        section = added_info[member]['section'] if member in added_info else frame.section_of[member].name
        data['member'] = dict(section=section, classification=classification)
        data['colors'] = dict(connection=moment_frames.COLORS[classification])
        if member in results:
            result = results[member]
            family = structural_viewer._governing_family(result['combo'])
            data['colors'].update(utilisation=visualize.util_color(result['dcr']),
                                  governing=structural_viewer.GOVERN_COLOR[family])
            data['member'].update(dcr=result['dcr'], combo=result['combo'])
        packed[member] = data
    return packed, list(zip(parts, meshes))


def mural_uv(vertices, image):
    y, z = vertices[:, 1], vertices[:, 2]
    width, height = np.ptp(y), np.ptp(z)
    scale = max(width / image.width, height / image.height)
    return np.column_stack((.5 + (np.mean([y.min(), y.max()]) - y) / (scale * image.width),
                            .5 + (z - np.mean([z.min(), z.max()])) / (scale * image.height)))


def export_models(openscad, model, output, frame, cuts, view_id='accepted', results=None, view_details=None,
                  *, added_info=None, hidden_frame=(), classes=None, south_entry=None,
                  steel_fascia=False):
    layout = layout_catalogue(openscad, model)
    if not layout:
        raise SystemExit('No OpenSCAD layout parts found')
    added_info = added_info or {}
    parts = [part for part in PARTS if not added_info or part.category != 'frame'] + layout
    if steel_fascia:
        parts = [Part('Upper roof soffit', 'roofs', 'roof', part.color, piece=part.piece)
                 if part.piece == 'roof-trim' else part for part in parts]
    if south_entry:
        parts = [part for part in parts if part.kind != 'doors'] + [
            Part('North doors', 'doors', 'doors', '#738ea9', piece='north-doors'),
            Part('South entry door', 'doors', 'doors', '#738ea9', piece='south-entry'),
        ]
    names = [re.sub(r'[^a-z0-9]+', '-', p.name.lower()).strip('-') for p in parts]
    if len(set(names)) != len(names):
        raise SystemExit('Duplicate OpenSCAD part filenames')
    if results is None:
        results = frame_results(frame, cuts)
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = [output / f'{name}.stl' for name in names]
        meshes = list(pool.map(lambda path, part: export_stl(openscad, model, path, part), paths, parts))
        packed, frame_meshes = pack_frame(openscad, model, frame, results, pool, added_info, hidden_frame, classes or {})

    assembly = list(zip(parts, meshes)) + (frame_meshes if added_info else [])
    limits = np.array([m.bounds for _, m in assembly])
    lower, upper = limits[:, 0].min(axis=0), limits[:, 1].max(axis=0)
    scene = trimesh.Scene()
    image = Image.open(MURAL).convert('RGB')
    for part, mesh in assembly:
        if part.category != 'frame':
            packed[part.name] = pack_mesh(part, mesh)
        uv = texture = None
        if part.kind == 'mural':
            uv, texture = mural_uv(mesh.vertices, image), image
            packed[part.name]['uv'] = encode(uv, '<f4')
        mesh.apply_transform(STL_TO_GLTF)
        srgb = np.array(list(bytes.fromhex(part.color[1:]))) / 255
        linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
        material = trimesh.visual.material.PBRMaterial(
            name=part.name, baseColorFactor=[*linear, part.opacity], roughnessFactor=.8,
            metallicFactor=.1 if part.kind == 'frame' else 0,
            alphaMode='BLEND' if part.opacity < 1 else 'OPAQUE', baseColorTexture=texture,
        )
        mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=material)
        scene.add_geometry(mesh, node_name=part.name, geom_name=part.name, metadata={'category': part.category})
    (output / 'garage.glb').write_bytes(scene.export(file_type='glb'))
    print(f'Exported {len(assembly)} OpenSCAD meshes in {len({part.category for part, _ in assembly})} categories.')
    views = json.loads(MODEL_VIEWS.read_text())
    current = next(view for view in views if view['id'] == view_id)
    current_dir = str(Path(current['page']).parent)
    links = [dict(label=view['label'], href=relpath(view['page'], current_dir),
                  current=view['id'] == view_id) for view in views if view['id'] == 'accepted']
    view = dict(title='Garage renovation', sub=current['description'], models=links,
                initialPreset='assembly' if view_id == 'accepted' else 'frame',
                initialColor=current.get('color', 'white'),
                dims=' × '.join(f'{size/1000:.2f}' for size in upper-lower) + ' m (E–W × N–S × H)',
                lower=lower.tolist(), upper=upper.tolist(),
                hasResults=bool(results), utilisation=visualize.UTIL_STOPS,
                governing=structural_viewer.GOVERN_COLOR, connection=moment_frames.COLORS,
                mural='data:image/jpeg;base64,' + b64encode(MURAL.read_bytes()).decode('ascii'))
    if view_details:
        view.update(view_details)
    if south_entry:
        view['southEntry'] = dict(hinge=[south_entry['east_jamb'] * 25.4,
                                       south_entry['hinge_y'] * 25.4, 0],
                                  swing=south_entry['swing_degrees'])
    data = f'const MESH_Q={MESH_QUANTUM}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(packed)};'
    template = (SOURCE / 'preview.html').read_text()
    page = template.replace('/*TITLE*/', view['title']).replace('/*DATA*/', data.replace('</', '<\\/'))
    (output / 'garage-3d.html').write_text(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Output directory for the model and browser preview')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument('--accepted-crane', action='store_true',
                          help='Rebuild the accepted garage viewer and sliding-crane analysis')
    variants.add_argument('--flat-cap', action='store_true', help='Rebuild the previous flat-cap assembly')
    variants.add_argument('--level-end-rafters', action='store_true',
                          help='Build the accepted level end rafters (the default)')
    variants.add_argument('--sloped-end-rafters', dest='level_end_rafters', action='store_false',
                          help='Rebuild the previous W8×24 roof with sloped end rafters')
    variants.add_argument('--ground-floor-north-brace', action='store_true',
                          help='Rebuild the previous level-end-rafter layout with ground-floor BR-N-2')
    parser.set_defaults(level_end_rafters=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    if args.accepted_crane:
        from accepted_crane import build_accepted
        build_accepted(args.openscad, output)
        return

    if not args.flat_cap:
        from accepted_layout import build_accepted_layout
        build_accepted_layout(args.openscad, output, level_end_rafters=args.level_end_rafters,
                              upper_north_brace=args.level_end_rafters and not args.ground_floor_north_brace)
        return

    frame, _, info = lean_to_rafters.build()
    model = output / 'garage.scad'
    write_scad(model, frame, info['cuts'])
    export_models(args.openscad, model, output, frame, info['cuts'], view_id='flat-cap-baseline',
                  view_details={'initialPreset': 'assembly'})


if __name__ == '__main__':
    main()
