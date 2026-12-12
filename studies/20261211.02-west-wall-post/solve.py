"""Isolate the effect of adding only the west post to the inherited crane runs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import argparse
import json

from post import HERE, NAME, BASE_NODE, B1A, B2, add_to_frame, accepted_crane, roof_fascia
from solve_review import change_for_test


class Finished(Exception):
    """Stop before the accepted exporter checks an unchanged member roster."""


def check(state, variant, openscad, shear=False, site=B1A, omit_floor_wind=False):
    solve = roof_fascia.solve
    row = {}

    def solve_with_post(cap, *, load_builder, **options):
        add_to_frame(cap.frame, site)
        if shear:
            # Diagnostic only. Both ends meeting BWI at each station release bending.
            for crossing in (B1A, B2):
                beam, joint = crossing.beam, crossing.joint
                assert sum(m == beam and joint in (i, j) for m, i, j in cap.frame.segments) == 2
                cap.frame.pinned_ends.append((beam, joint))

        def factory(*args, **kwargs):
            builder = load_builder(*args, **kwargs)
            if omit_floor_wind:
                change_for_test(builder, 'floor_wind_off')
                row['wind_on_interior_floors'] = False
            factory.model = builder.model
            return builder

        result = solve(cap, load_builder=factory, **options)
        residual = max(abs(v) for values in result['force_balance_residual_lb_pynite_xyz'].values()
                       for v in values)
        if residual >= .2:
            raise ValueError(f'Check equilibrium: {residual} lb')
        base = factory.model.nodes[BASE_NODE]
        row.update(crane=state, roof_deck_lb_per_in=options['deck_shear'],
                   max_force_residual_lb=round(residual, 5),
                   base_service_D_plus_L_lb=round(float(base.RxnFY['S2 D+L']), 1),
                   base_strength_lb=result['reactions'][BASE_NODE],
                   strength_governing_compression=max(roof_fascia.roof.loads.strength_combos('L100'),
                                                       key=base.RxnFY.get),
                   member_demand_capacity={m:round(float(result['members'][m]['dcr']), 4)
                                           for m in (NAME, 'BWI', 'B-1A', 'B-2')})
        if site == B2:
            # Capture the signed minimum as well as the gravity maximum.
            cases = roof_fascia.roof.loads.strength_combos('L100')
            minimum = min(cases, key=base.RxnFY.get)
            row.update(station=site.station, minimum_base_reaction_lb=round(float(base.RxnFY[minimum]), 1),
                       minimum_case=minimum, floor_check_flags=result['deflection_violations'],
                       crossing_vertical_D_plus_L_in={
                           c.station:round(float(factory.model.nodes[c.joint].DY['S2 D+L']), 4)
                           for c in (B1A, B2)})
        print(row, flush=True)
        raise Finished

    with TemporaryDirectory() as work, patch.object(roof_fascia, 'solve', solve_with_post):
        try:
            accepted_crane.run_state(Path(work), openscad, state, [variant])
        except Finished:
            return row
    raise RuntimeError('Post check did not run')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state', choices=['deployed', 'stowed'])
    parser.add_argument('--shear', action='store_true', help='Separate connection sensitivity')
    parser.add_argument('--openscad', default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    results = [check(args.state, key, args.openscad, args.shear) for key in ('second', 'soft-second')]
    suffix = '-shear' if args.shear else ''
    (HERE / f'{args.state}{suffix}.json').write_text(json.dumps(results, indent=2, allow_nan=False)+'\n')
