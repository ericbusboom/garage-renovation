"""Build the isolated roof connection trial with its own PyNite results."""
import argparse
from dataclasses import asdict
from pathlib import Path
import shutil
import sys

from screen import E_TOP_NORTH, HERE, ROOF_WEST, analysis, build, lean_to_rafters, solve, studies

sys.path.insert(0, str(HERE.parents[1] / 'src' / 'garage-openscad'))
from build import export_models, frame_results, write_scad

CASE = 'west-roof-pin-east-major-release'


def trial_details(frame, result):
    accepted, _, info = lean_to_rafters.build()
    baseline = frame_results(accepted, info['cuts'])
    if not baseline:
        raise SystemExit('The joint comparison needs the matching accepted analysis')
    joints = [
        ('R-W3 at W3', ROOF_WEST, 'Both bending rotations released', [-1, -.6, .5]),
        ('E.top at N2', E_TOP_NORTH, 'One bending rotation released', [1, .75, .45]),
    ]
    return dict(joints=[dict(label=label, point=[25.4 * c for c in frame.xyz(node)],
                             release=release, direction=direction)
                        for label, (_, node), release, direction in joints],
                comparison=[dict(member=m, before=baseline[m]['dcr'], after=result.members[m].dcr)
                            for m in ('W3', 'E.top', 'B-2')])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Temporary output directory for the connection trial')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    output = args.output.resolve()
    if (HERE.parents[1] / 'viz').resolve() in (output, *output.parents):
        parser.error('Build outside viz and review the trial before copying it into its own release.')
    frame, spec, info = build(CASE)
    result = solve(CASE, frame, spec)
    if not result.drift or not studies._passes(frame, result):
        raise SystemExit('The rebuilt connection trial did not reproduce a passing screen')
    output.mkdir(parents=True, exist_ok=True)
    scad = output / 'garage.scad'
    write_scad(scad, frame, info['cuts'])
    export_models(args.openscad, scad, output, frame, info['cuts'], view_id='connection-trial',
                  results={name: asdict(member) for name, member in result.members.items()},
                  view_details=trial_details(frame, result))


if __name__ == '__main__':
    main()
