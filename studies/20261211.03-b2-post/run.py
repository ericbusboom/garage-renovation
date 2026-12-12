"""B-2 post study. Share the single-post solver and CAD pipeline with the B-1A study."""
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'20261211.02-west-wall-post'))
from post import B2, ROOT
from solve import check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['build', 'deployed', 'stowed', 'wind-check'])
    parser.add_argument('--shear', action='store_true', help='Run the separate beam release sensitivity')
    parser.add_argument('--openscad', default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args = parser.parse_args()
    if args.action == 'build':
        from generate import generate
        generate(args.openscad, ROOT/'viz'/HERE.name, site=B2)
        return
    if args.action == 'wind-check':
        # Isolate the inherited interior floor pressure in the worst uplift case.
        result = check('deployed', 'soft-second', args.openscad, shear=True, site=B2,
                       omit_floor_wind=True)
        (HERE/'wind-check.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
        return
    results = [check(args.action, key, args.openscad, args.shear, site=B2)
               for key in ('second', 'soft-second')]
    suffix = '-shear' if args.shear else ''
    (HERE/f'{args.action}{suffix}.json').write_text(json.dumps(results, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
