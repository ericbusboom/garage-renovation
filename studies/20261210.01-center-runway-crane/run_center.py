#!/usr/bin/env python3
"""Rerun the whole garage with a third W8×24 carrying four tandem crane trolleys."""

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
import completion
from check import continuous_kingposts
from run import ISOLATED, RUNS, crane_demand, load_basis, solve_study

MEMBER = "Cross Center girder"
TROLLEY_OFFSET = 4.0
BOOM_WEIGHT = 240.0
CARRIAGE_WEIGHT = 220.0
TIP_GEAR = 250.0
IMPACT = 1.25
E, IX = 29e6, 82.7


def add_runway(cap, demand, *, pin_bending=False):
    x = demand["x_in"]
    frame = cap.frame
    z = cap.fascia_soffit + cap.girder_section.d / 2
    a = completion._split(frame, "CT.top", (x, cap.y0, z), "Center runway south")
    b = completion._split(frame, "R-W4", (x, cap.y1, z), "Center runway north")
    s = cap.girder_section
    completion._add_member(frame, MEMBER, a, b, s.name, s.b, s.d, "Beams",
                           note="Added center crane runway; carries no assigned roof tributary loads")
    for station, row in demand["reactions_on_building"][MEMBER].items():
        completion._split(frame, MEMBER, (x, row["y"], z), f"{MEMBER} crane {station}")
    if pin_bending:
        frame.pinned_ends.extend(((MEMBER, a), (MEMBER, b)))
    frame.unbraced_length_overrides[MEMBER] = cap.y1 - cap.y0
    frame.version = "three-girder-center-runway-20261210"


def demand_case(geometry, equipment=False):
    d = crane_demand(geometry)
    x = d["x_in"]
    f, r, p = d["front_y_in"], d["rear_y_in"], d["tip_y_in"]
    span, a = f-r, p-f
    tip = (d["tip_load_lb"] + TIP_GEAR) * IMPACT if equipment else d["tip_load_lb"]
    w = BOOM_WEIGHT if equipment else 0
    wc = CARRIAGE_WEIGHT if equipment else 0
    boom_center = (d["tail_y_in"]+p)/2
    net = tip + w + wc
    uplift = (tip*a + w*(boom_center-f) - wc*span/2) / span
    down = net + uplift
    d["reactions_on_building"] = {MEMBER: {
        row + " " + part: dict(x=x, y=y+sign*TROLLEY_OFFSET, force_z_lb=force/2)
        for row, y, force in (("front", f, -down), ("rear", r, uplift))
        for part, sign in (("south", -1), ("north", 1))
    }}
    rows = d["reactions_on_building"][MEMBER].values()
    assert math.isclose(sum(row["force_z_lb"] for row in rows), -net)
    assert math.isclose(sum(row["y"]*row["force_z_lb"] for row in rows),
                        -(tip*p+w*boom_center+wc*(f+r)/2))
    d.update(total_modeled_vertical_lb=net, equipment_sensitivity=equipment, vertical_impact=IMPACT if equipment else 1,
             tip_group_lb=tip, boom_self_weight_lb=w, moving_carriage_weight_lb=wc,
             front_row_down_lb=down, rear_row_up_lb=uplift, trolley_pair_spacing_in=2*TROLLEY_OFFSET)
    d.pop("front_crossmember_bending_lb_ft")
    d.pop("rear_crossmember_bending_lb_ft")
    # Effective pair resultants for the boom. Four points are used for the runway solve.
    heel = r-d["tail_y_in"]
    q = w/(span+a+heel)
    d["boom_front_moment_lb_ft"] = (tip*a+q*a*a/2)/12
    d["trial_boom"] = dict(Ix_in4=IX, steel_E_psi=E, section="W8×24",
                           tip_deflection_from_boom_bending_in=(
                               tip*a*a*(span+a)/3 + q*a**3*(a/8+span/6)
                               - q*span**3*a/24 + q*heel**2*span*a/12)/(E*IX))
    return d


def end_forces(builder):
    pieces = [builder.model.members[name] for name in builder.index[MEMBER]]
    return {side: float(-(elm.T().T @ elm.F(ISOLATED))[dof, 0])
            for side, elm, dof in (("CT.top", pieces[0], 1), ("R-W4", pieces[-1], 7))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--case", required=True, choices=("static", "equipment", "accepted-roof", "pinned-equipment"))
    parser.add_argument("--only", nargs="+", choices=RUNS, default=list(RUNS))
    args = parser.parse_args()
    cap, load_builder, *_ = accepted_analysis_model(args.openscad, upper_north_brace=True)
    geometry = load_basis()
    pinned = args.case == "pinned-equipment"
    d = demand_case(geometry, args.case in {"equipment", "pinned-equipment"})
    add_runway(cap, d, pin_bending=pinned)

    class CenterLoads(load_builder):
        def __init__(self, *positional, **keywords):
            super().__init__(*positional, **keywords)
            if args.case != "accepted-roof":
                continuous_kingposts(cap, self.model)
            CenterLoads.instance = self

    for name in args.only:
        result = solve_study(cap, CenterLoads, d, name, additional_members=(MEMBER,))
        if not RUNS[name][0]:
            forces = end_forces(CenterLoads.instance)
            assert math.isclose(sum(forces.values()), -d["total_modeled_vertical_lb"], abs_tol=.1)
            result["crane_only"]["center_runway_end_vertical_lb"] = forces
        result["crane_load_basis"] = d
        result["center_runway_end_bending_released"] = pinned
        result["kingposts_continuous"] = args.case != "accepted-roof"
        (OUT / f"{args.case}-{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(args.case, name, result["members"][MEMBER]["dcr"],
              result.get("governing_elastic_mode", {}).get("multiplier"), flush=True)


if __name__ == "__main__":
    main()
