"""Screen joint alternatives in independent copies of the accepted garage frame."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src' / 'structural-analysis-v6'))

import analysis
import completion
import frame as structural_frame
import lean_to_rafters
import studies

B2_WEST = ('B-2', '@-34,185')
ROOF_WEST = ('R-W3', '@-34,185,225.25')
E_TOP_NORTH = ('E.top', 'N2.top')
E_TOP_POSTS = (('E.top', '@211.5,71,228.75'), ('E.top', '@211.5,185,228.75'), E_TOP_NORTH)
BRACE = 'E.upper.trial'
CASES = {
    'accepted': (),
    'west-floor-pin': (B2_WEST,),
    'west-roof-pin': (ROOF_WEST,),
    'east-edge-north-pin': (E_TOP_NORTH,),
    'east-edge-simple': E_TOP_POSTS,
    'west-floor-and-east-edge': (B2_WEST, E_TOP_NORTH),
    'east-edge-simple-with-brace': E_TOP_POSTS,
    'west-floor-pin-east-edge-simple-with-brace': (B2_WEST, *E_TOP_POSTS),
    'west-roof-pin-east-edge-simple-with-brace': (ROOF_WEST, *E_TOP_POSTS),
    'west-floor-east-north-pin-with-brace': (B2_WEST, E_TOP_NORTH),
    'west-roof-and-east-north-pin': (ROOF_WEST, E_TOP_NORTH),
    'west-roof-pin-east-major-release': (ROOF_WEST,),
    'west-roof-pin-east-minor-release': (ROOF_WEST,),
    'twist-release-only': (),
}
DIRECTIONAL_RELEASES = {
    'twist-release-only': ((*ROOF_WEST, 3), (*E_TOP_NORTH, 3)),
    'west-roof-pin-east-major-release': ((*E_TOP_NORTH, 5),),
    'west-roof-pin-east-minor-release': ((*E_TOP_NORTH, 4),),
}
C2 = 'C2 1.2D+1.6L+0.5Lr'
C2_LOADS = {'D': 1.2, 'L100': 1.6, 'Lr': .5}


def build(case):
    frame, spec, info = lean_to_rafters.build()
    frame.pinned_ends.extend(CASES[case])
    if case.endswith('with-brace'):
        completion._add_member(frame, BRACE, '@211.5,185,228.75', '@211.5,268',
                               'HSS2-1/2X2-1/2X1/8', 2.5, 2.5, 'Bracing',
                               note='trial diagonal from E.W3 roof head to N2 loft joint')
    return frame, spec, info


def model_with_directional_releases(releases, *args, **kwargs):
    model, index = structural_frame.build(*args, **kwargs)
    for member, node, rotation in releases:
        touched = False
        for name in index[member]:
            element = model.members[name]
            if element.i_node.name == node:
                element.Releases[rotation] = True
                touched = True
            if element.j_node.name == node:
                element.Releases[rotation + 6] = True
                touched = True
        if not touched:
            raise ValueError(f'No element of {member} touches {node}')
    return model, index


def solve(case, frame, spec):
    # Copy the module reference used by analysis, leaving the baseline member builder intact.
    if case in DIRECTIONAL_RELEASES:
        from functools import partial
        from types import SimpleNamespace
        override = partial(model_with_directional_releases, DIRECTIONAL_RELEASES[case])
        model_api = SimpleNamespace(**{**vars(structural_frame), 'build': override})
        with patch.object(analysis, 'framemod', model_api):
            return analysis.run(frame, spec['parameters'], 'L100', second_order=True)
    return analysis.run(frame, spec['parameters'], 'L100', second_order=True)


def summarize(member):
    return {key: value for key, value in asdict(member).items()
            if key in ('member', 'section', 'dcr', 'mode', 'combo', 'P', 'Mz', 'My', 'V', 'flags')}


def screen(case):
    frame, spec, _ = build(case)
    result = solve(case, frame, spec)
    drift = min((v['ratio'] for v in result.drift.values() if v['ratio']), default=None)
    tracked = ('W3', 'E.top', 'B-2', 'BW', 'W4', 'R-W3', 'E.W3', 'N2', BRACE)
    directional = [(m, n, {3: 'Rx', 4: 'Ry', 5: 'Rz'}[axis]) for m, n, axis in DIRECTIONAL_RELEASES.get(case, ())]
    row = dict(case=case, bending_releases=CASES[case], directional_releases=directional,
               stable=result.stable, message=result.message, drift=drift,
               passes=bool(result.drift) and studies._passes(frame, result),
               max_dcr=result.max_dcr if result.stable else None,
               deflection=analysis.deflection_violations(frame, result),
               tracked={name: summarize(result.members[name]) for name in tracked if name in result.members},
               worst=[summarize(m) for m in sorted(result.members.values(), key=lambda m: -m.dcr)[:5]])
    print(case, {name: round(row['tracked'][name]['dcr'], 3) for name in ('W3', 'E.top') if name in row['tracked']},
          row['max_dcr'], drift, row['passes'], result.message, flush=True)
    return row


def gravity_comparison():
    frame, spec, _ = build('accepted')
    moments = {}
    check_members = analysis._check_members

    def read_hotspots(f, model, index, lengths, strength, service, override):
        for member, node in (('W3', B2_WEST[1]), ('E.top', E_TOP_POSTS[1][1])):
            # These are the ends that governed the accepted C2 combined-force ratios.
            el = next(model.members[name] for name in index[member] if model.members[name].i_node.name == node)
            moments[member] = {name: dict(strong_kip_ft=round(el.moment('Mz', 0, name) / 12000, 3),
                                         weak_kip_ft=round(el.moment('My', 0, name) / 12000, 3),
                                         torsion_kip_ft=round(el.torque(0, name) / 12000, 3))
                               for name in strength}
        return check_members(f, model, index, lengths, strength, service, override)

    with patch.object(analysis, '_check_members', read_hotspots):
        run = analysis.run(frame, spec['parameters'], 'L100', with_service=False, second_order=True,
                           combos={C2: C2_LOADS, 'Without loft live': {'D': 1.2, 'Lr': .5},
                                   'Factored loft live only': {'L100': 1.6}})
    if not run.stable:
        raise ValueError(run.message)
    return moments


if __name__ == '__main__':
    cases = sys.argv[1:] or CASES
    path = HERE / 'screening.json'
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(screen, cases))
    if sys.argv[1:] and path.exists():
        data = json.loads(path.read_text())
        data['cases'] = [row for row in data['cases'] if row['case'] not in cases] + rows
    else:
        data = dict(cases=rows, gravity=gravity_comparison())
    path.write_text(json.dumps(data, indent=2) + '\n')
