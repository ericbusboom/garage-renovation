"""Screen lighter above-loft steel on an independent copy of the accepted frame."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src' / 'structural-analysis-v6'))

import analysis
import lean_to_rafters
import studies

POSTS = ('W1', 'W2', 'S3', 'E.clerestory', 'E.W3')
ROOF_BEAMS = ('R-W1', 'R-W3', 'R-W4')
FLAT_RAFTERS = tuple(f'RF @ {station}' for station in ('6.9167', '47.833', '88.75', '129.67', '170.58'))
CASES = {
    'all-posts-4': dict.fromkeys(POSTS, 'HSS4X4X3/16'),
    'all-posts-3': dict.fromkeys(POSTS, 'HSS3X3X3/16'),
    'two-by-four-posts': dict.fromkeys(POSTS, 'HSS2X4X1/8'),
    'mixed-posts': dict(zip(POSTS, ('HSS3X3X1/8', 'HSS4X4X3/16', 'HSS3X3X1/8', 'HSS4X4X3/16', 'HSS4X4X1/4'))),
    'light-roof-beams': dict.fromkeys(ROOF_BEAMS, 'HSS4X6X1/4'),
    'thin-upper-edge': {'E.top': 'HSS4X4X3/16'},
}
CASES.update({
    'combined-4': CASES['light-roof-beams'] | CASES['all-posts-4'],
    'combined-3': CASES['light-roof-beams'] | CASES['all-posts-3'],
    'combined-2x4': CASES['light-roof-beams'] | CASES['two-by-four-posts'],
    'combined-mixed': CASES['light-roof-beams'] | CASES['mixed-posts'],
    'combined-short-posts': CASES['light-roof-beams'] | dict.fromkeys(('W1', 'S3'), 'HSS2X4X1/8'),
    'combined-west-posts': CASES['light-roof-beams'] | {'W1': 'HSS2X4X1/8', 'S3': 'HSS2X4X1/8',
                                                     'W2': 'HSS4X4X3/16'},
    'combined-keep-east': CASES['light-roof-beams'] | {'W1': 'HSS2X4X1/8', 'S3': 'HSS2X4X1/8',
                                                     'W2': 'HSS4X4X3/16', 'E.clerestory': 'HSS4X4X3/16'},
})
CASES['combined-mixed-deeper-rafters'] = CASES['combined-mixed'] | dict.fromkeys(FLAT_RAFTERS, 'HSS2X3X1/8')


def build(case):
    frame, spec, info = lean_to_rafters.build()
    for member, section in CASES[case].items():
        frame.section_of[member] = lean_to_rafters.T.section(section)
    return frame, spec, info


def screen(case):
    frame, spec, _ = build(case)
    accepted, _, _ = lean_to_rafters.build()
    result = analysis.run(frame, spec['parameters'], 'L100', second_order=True)
    violations = analysis.deflection_violations(frame, result)
    drift = min((v['ratio'] for v in result.drift.values() if v['ratio']), default=None)
    row = dict(case=case, sections=CASES[case], pounds=round(frame.total_weight(), 1),
               saved_lb=round(accepted.total_weight()-frame.total_weight(), 1),
               max_dcr=result.max_dcr, drift=drift, stable=result.stable,
               passes=bool(result.drift) and studies._passes(frame, result),
               violations=violations, message=result.message,
               worst=[asdict(m) for m in sorted(result.members.values(), key=lambda m: -m.dcr)[:5]])
    print(case, row['saved_lb'], round(row['max_dcr'], 3), drift, row['passes'], flush=True)
    return row


if __name__ == '__main__':
    choices = sys.argv[1:] or list(CASES)
    if bad := set(choices) - CASES.keys():
        raise SystemExit(f'Unknown cases: {sorted(bad)}')
    path = HERE / 'screening.json'
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(screen, choices))
    if sys.argv[1:] and path.exists():
        updated = {r['case'] for r in results}
        results = [r for r in json.loads(path.read_text()) if r['case'] not in updated] + results
    path.write_text(json.dumps(results, indent=2) + '\n')
