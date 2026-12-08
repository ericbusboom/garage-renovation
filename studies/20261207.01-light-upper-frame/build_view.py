"""Build the lightest passing study case as a separate OpenSCAD viewer."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import sys

from screen import HERE, build, analysis, studies

sys.path.insert(0, str(HERE.parents[1] / 'src' / 'garage-openscad'))
from build import export_models, write_scad


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Separate working directory for this experimental model')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    output = args.output.resolve()
    if (HERE.parents[1] / 'viz').resolve() in (output, *output.parents):
        parser.error('Build outside viz, then review the experimental viewer before copying it into its release.')
    rows = json.loads((HERE / 'screening.json').read_text())
    selected = max((row for row in rows if row['passes']), key=lambda row: row['saved_lb'])
    frame, spec, info = build(selected['case'])
    result = analysis.run(frame, spec['parameters'], 'L100', second_order=True)
    if not result.drift or not studies._passes(frame, result):
        raise SystemExit(f"The rebuilt {selected['case']} case did not reproduce the passing screen")
    output.mkdir(parents=True, exist_ok=True)
    model = output / 'garage.scad'
    write_scad(model, frame, info['cuts'])
    export_models(args.openscad, model, output, frame, info['cuts'], view_id='light-upper-frame',
                  results={name: asdict(member) for name, member in result.members.items()})
    print(f"Experimental model: {selected['case']} ({selected['saved_lb']} lb lighter)")


if __name__ == '__main__':
    main()
