#!/usr/bin/env python3
"""Apply the continuous kingpost trial detail to the 2,000 lb crane load model."""

import argparse
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "viz" / HERE.name
sys.path[:0] = [str(ROOT / "src/garage-openscad"),
                str(ROOT / "studies/20261209.11-roof-deck-bracing"),
                str(ROOT / "studies/20261209.16-crane-tip-load")]

from accepted_layout import accepted_analysis_model
from check import continuous_kingposts
from run import RUNS, crane_demand, load_basis, solve_study


def joint_moments(cap, model):
    """Combined biaxial bending in the continuous tube at the interior joint."""
    import loads

    result = {}
    combos = loads.strength_combos(loads.DESIGN_LIVE_CASE)
    for name in ("Cross W web 02", "Cross E web 02"):
        pieces = cap.segment_groups[name]
        assert len(pieces) == 2 and pieces[0][0].end == pieces[1][0].start
        element = model.members[f"{name}#0"]
        case = max(combos, key=lambda c: math.hypot(*(element.moment(a, element.L(), c)
                                                    for a in ("My", "Mz"))))
        moments = [float(element.moment(axis, element.L(), case)) for axis in ("My", "Mz")]
        result[name] = dict(combo=case, local_My_lb_in=moments[0], local_Mz_lb_in=moments[1],
                            resultant_bending_lb_ft=math.hypot(*moments) / 12)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--only", nargs="+", choices=RUNS, default=list(RUNS))
    args = parser.parse_args()
    cap, load_builder, *_ = accepted_analysis_model(args.openscad, upper_north_brace=True)
    demand = crane_demand(load_basis())

    class ContinuousLoads(load_builder):
        def __init__(self, *positional, **keywords):
            super().__init__(*positional, **keywords)
            continuous_kingposts(cap, self.model)
            ContinuousLoads.model = self.model

    OUT.mkdir(exist_ok=True)
    for name in args.only:
        result = solve_study(cap, ContinuousLoads, demand, name)
        if RUNS[name][0]:
            result["continuous_kingpost_joint_bending"] = joint_moments(cap, ContinuousLoads.model)
        result["trial"] = "Continuous cross-truss kingposts through the two level end-rafter joints"
        (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(result.get("governing_elastic_mode", {}).get("multiplier", ""), flush=True)

if __name__ == "__main__":
    main()
