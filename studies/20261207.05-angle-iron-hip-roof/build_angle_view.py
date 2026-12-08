"""Export the angle-iron hip framing and pack the interactive roof study."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOF_STUDY = HERE.parent / '20261207.04-tapered-roof-comparison'
sys.path.insert(0, str(ROOF_STUDY))
from build_roof_view import SOURCE, Part, context_meshes, export_stl, frame_data, lean_to_rafters

PARTS = (
    Part('Transverse trusses', 'trusses', 'cross-trusses', '#235b85'),
    Part('Hip trusses', 'trusses', 'hip-trusses', '#8a522a'),
    Part('Center ridge member', 'trusses', 'ridge', '#67439a'),
    Part('Schematic bearing seats', 'trusses', 'bearings', '#4f5d65'),
    Part('Upper roof skin', 'skin', 'skin', '#627483'),
    Part('East lean-to', 'context', 'lean-to', '#454e58'),
)

CONFIGURATION = dict(
    title='Angle-iron hip roof',
    description='Two transverse trusses at the ridge junctions, four hip trusses to the corners, '
                'and a short member along the center ridge.',
    legend=[dict(name=p.name, color=p.color) for p in PARTS[:4]],
)


def write_model(path):
    frame, _, info = lean_to_rafters.build()
    definitions = f'frame_members = {json.dumps(frame_data(frame, info["cuts"]))};'
    modules = [(SOURCE / name).read_text() for name in ('frame.scad', 'walls.scad', 'roofs.scad')]
    path.write_text('\n'.join([definitions, *modules, (HERE / 'angle-iron.scad').read_text()]))
    return frame


def render(output, openscad, parts=PARTS, configuration=CONFIGURATION, model_values=None):
    with TemporaryDirectory(prefix='garage-angle-roof-') as temp:
        work = Path(temp)
        model = work / 'angle-iron.scad'
        write_model(model)
        if model_values:
            model.write_text('\n'.join(f'{k} = {json.dumps(v)};' for k, v in model_values.items())
                             + '\n' + model.read_text())
        meshes = []
        for index, part in enumerate(parts):
            stl = work / f'{index}-{part.kind}.stl'
            export_stl(openscad, model, stl, part)
            meshes.append(dict(name=part.name, option=part.category, color=part.color,
                               stl=b64encode(stl.read_bytes()).decode('ascii')))

    data = dict(parts=meshes, context=context_meshes(), configuration=configuration)
    template = (ROOF_STUDY / 'roof-view.html.in').read_text()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace('/*DATA*/', json.dumps(data)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Output HTML file')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    render(args.output, args.openscad)


if __name__ == '__main__':
    main()
