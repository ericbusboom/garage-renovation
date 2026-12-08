"""Visualize the purlins, end rafters and bracing in the PyNite roof trial."""
import argparse
from pathlib import Path
import shutil

from build_angle_view import PARTS, Part, render
from check_roof import eave_post_stations, layout, read_layout

SUPPORTS = Part('Purlins and end rafters', 'trusses', 'panel-supports', '#3c7371')
BRACES = Part('Roof-plane bracing', 'bracing', 'plane-braces', '#986a2d')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Output HTML file')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    raw, frame = read_layout(args.openscad)
    main_bars, purlins, braces, _ = layout(raw, eave_post_stations(frame))
    ridge = next(bar for bar in main_bars if bar.role == 'ridge')
    ridge_span = tuple(sorted((ridge.start, ridge.end)))
    spans = {tuple(sorted((a,b))) for _, a, b in purlins if a != b} - {ridge_span}
    members = [[SUPPORTS.kind, a, b, 2, 4] for a,b in sorted(spans)]
    members += [[SUPPORTS.kind, bar.start, bar.end, 2, 4] for bar in main_bars if bar.role == 'end_rafter']
    members += [[SUPPORTS.kind, bar.start, bar.end, 2, 2] for bar in main_bars if bar.role == 'seat']
    members += [[BRACES.kind, bar.start, bar.end, 1.5, 1.5] for bar in braces]
    configuration = dict(
        title='Angle-iron roof with panel supports',
        description='Purlins run across the roof faces. Two end rafters shorten their spans and bear over the side posts.',
        legend=[dict(name=p.name, color=p.color) for p in (*PARTS[:4], SUPPORTS, BRACES)],
    )
    render(args.output, args.openscad, (*PARTS, SUPPORTS, BRACES), configuration,
           dict(study_chord_leg=3, study_web_leg=2, study_secondary=members))


if __name__ == '__main__':
    main()
