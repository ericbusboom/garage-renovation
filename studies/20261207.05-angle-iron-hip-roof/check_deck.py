"""Re-screen the cap with one intermediate purlin row and a structural steel deck."""
import argparse
import json
from pathlib import Path
import shutil

import numpy as np

from check_roof import HERE, Profile, angle_profile, area_xy, eave_post_stations, layout, read_layout, solve

SUBDIVISIONS = 2
DECK_DEAD_PSF = 1.9
SUCTION_PSF = 25
# Gross area and weak I, effective strong section properties from the submittals.
CHANNEL4 = Profile(0.443, 0.159, 1.098, 0.000473, 0.135, 0.498, 50_000)
CHANNEL6 = Profile(0.556, 0.180, 2.860, 0.000594, 0.144, 0.916, 50_000)
TARGET = '4-inch C, larger webs and ridge'


def limiting_member(result):
    ratio, case, member = max(
        (item['screen_ratio'], case, item['member'])
        for case, value in result['cases'].items() if case != 'service'
        for item in value['limiting_by_role'].values()
    )
    return dict(screen_ratio=ratio, case=case, member=member)


def screen_ridge_tie(raw, stations, trials):
    cells = []
    roof = layout(raw, stations, subdivisions=SUBDIVISIONS, deck_cells=cells, ridge_tie=True)
    tie = next(bar for bar in roof[0] if bar.role == 'ridge_tie')
    profiles = {'purlin': CHANNEL4, 'end_rafter': CHANNEL6, 'ridge': angle_profile(3)}
    results = {}
    for shear in (5_000, 20_000):
        without = trials[f'{TARGET} / deck {shear / 1000:g} kip/in']
        with_tie = solve(*roof, SUCTION_PSF, 2, 2, profiles=profiles, deck_cells=cells,
                         deck_shear=shear, deck_dead_psf=DECK_DEAD_PSF)
        results[f'{shear / 1000:g} kip/in'] = dict(
            without_tie=limiting_member(without),
            with_tie=limiting_member(with_tie),
            tie_by_case={case: result['limiting_by_role']['ridge_tie']
                         for case, result in with_tie['cases'].items()},
        )
    return dict(section='L2×2×3/16', centerline_endpoints_in=[tie.start, tie.end],
                length_in=round(float(np.linalg.norm(np.subtract(tie.end, tie.start))), 2),
                deck_stiffness_sensitivity=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--openscad', default=shutil.which('openscad') or
                        '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    raw, frame = read_layout(args.openscad)
    stations = eave_post_stations(frame)
    cells = []
    roof = layout(raw, stations, subdivisions=SUBDIVISIONS, deck_cells=cells)
    if not np.isclose(sum(roof[1].values()), area_xy(raw[0][:4]), atol=0.1):
        raise ValueError('Deck loads do not cover the cap')
    _, heel, peak = raw[1][0][0]
    divisions = np.linalg.norm(np.subtract(heel, peak)) / SUBDIVISIONS
    trials = {}
    for name, channel, chord, web, ridge, stiffnesses in (
        ('4-inch C, drawn angles', CHANNEL4, 2, 1.5, 2, (20_000,)),
        (TARGET, CHANNEL4, 2, 2, 3, (5_000, 20_000)),
        ('4-inch C, larger angles', CHANNEL4, 3, 2, 3, (0, 5_000, 20_000)),
        ('6-inch C, larger angles', CHANNEL6, 3, 2, 3, (20_000,)),
    ):
        for shear in stiffnesses:
            profiles = {'purlin': channel, 'end_rafter': CHANNEL6, 'ridge': angle_profile(ridge)}
            result = solve(*roof, SUCTION_PSF, chord, web, profiles=profiles,
                           deck_cells=cells, deck_shear=shear, deck_dead_psf=DECK_DEAD_PSF)
            trials[f'{name} / deck {shear / 1000:g} kip/in'] = result

    output = dict(deck_weight_psf=DECK_DEAD_PSF, deck_span_in=round(divisions, 2),
                  suction_psf=SUCTION_PSF, roof_plane_steel_diagonals=0,
                  deck_membrane_cells=len(cells), intermediate_rows_per_face=SUBDIVISIONS-1, trials=trials)
    (Path(HERE) / 'deck-screen.json').write_text(json.dumps(output, indent=2) + '\n')
    tie = screen_ridge_tie(raw, stations, trials)
    (Path(HERE) / 'ridge-tie-screen.json').write_text(json.dumps(tie, indent=2) + '\n')


if __name__ == '__main__':
    main()
