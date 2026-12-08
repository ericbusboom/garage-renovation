"""Visualize the purlins, end rafters and bracing in the PyNite roof trial."""
import argparse
from pathlib import Path
import shutil

from build_angle_view import PARTS, Part, render
from check_roof import eave_post_stations, layout, read_layout
from check_deck import SUBDIVISIONS

SUPPORTS = Part('Purlins and end rafters', 'trusses', 'panel-supports', '#3c7371')
BRACES = Part('Roof-plane bracing', 'bracing', 'plane-braces', '#986a2d')
RIDGE_TIE = Part('Lower ridge tie', 'trusses', 'ridge-tie', PARTS[2].color)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Output HTML file')
    parser.add_argument('--decked', action='store_true', help='Show the one-row steel deck trial')
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    raw, frame = read_layout(args.openscad)
    stations = eave_post_stations(frame)
    if args.decked:
        main_bars, purlins, braces, _ = layout(raw, stations, subdivisions=SUBDIVISIONS, deck_cells=[])
    else:
        main_bars, purlins, braces, _ = layout(raw, stations)
    ridge = next(bar for bar in main_bars if bar.role == 'ridge')
    ridge_span = tuple(sorted((ridge.start, ridge.end)))
    spans = {tuple(sorted((a,b))) for _, a, b in purlins if a != b} - {ridge_span}
    purlin_shape = [1.625, 4, 'channel'] if args.decked else [2, 4]
    rafter_shape = [1.625, 6, 'channel'] if args.decked else [2, 4]
    members = [[SUPPORTS.kind, a, b, *purlin_shape] for a,b in sorted(spans)]
    members += [[SUPPORTS.kind, bar.start, bar.end, *rafter_shape]
                for bar in main_bars if bar.role == 'end_rafter']
    members += [[SUPPORTS.kind, bar.start, bar.end, 2, 2] for bar in main_bars if bar.role == 'seat']
    members += [[BRACES.kind, bar.start, bar.end, 1.5, 1.5] for bar in braces]
    extra_parts = (SUPPORTS,) if args.decked else (SUPPORTS, BRACES)
    configuration = dict(
        title='Angle-iron roof with panel supports',
        description='Purlins run across the roof faces. Two end rafters shorten their spans and bear over the side posts.',
        legend=[dict(name=p.name, color=p.color) for p in (*PARTS[:4], *extra_parts)],
    )
    if args.decked:
        configuration.update(title='Decked angle-iron roof',
                             description='A lower ridge tie connects the two transverse trusses beneath the center ridge. '
                                         'Each roof face has one intermediate channel row.',
                             legend=[dict(name=p.name, color=p.color)
                                     for p in (*PARTS[:3], RIDGE_TIE, PARTS[3], SUPPORTS)])
    parts = PARTS
    if args.decked:
        # Export each angle as a closed solid. Combining coincident L-shaped
        # ends into one STL can create non-manifold edges at export precision.
        angle_parts = tuple(Part(part.name, part.category, part.kind, part.color, piece=f'{i}/{j}')
                            for part, trusses in zip(PARTS[:2], raw[1:3])
                            for i, members_in_truss in enumerate(trusses)
                            for j in range(len(members_in_truss)))
        parts = (*angle_parts, *PARTS[2:], RIDGE_TIE)
        extra_parts = tuple(Part(SUPPORTS.name, SUPPORTS.category, SUPPORTS.kind, SUPPORTS.color, piece=str(i))
                            for i in range(len(members)))
    render(args.output, args.openscad, (*parts, *extra_parts), configuration,
           dict(study_chord_leg=2 if args.decked else 3, study_web_leg=2,
                study_ridge_leg=3, study_secondary=members))


if __name__ == '__main__':
    main()
