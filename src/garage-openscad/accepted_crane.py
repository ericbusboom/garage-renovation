#!/usr/bin/env python3
"""Build the accepted sliding-tube assembly and rerun its garage load envelopes."""

import argparse
import json
import math
from pathlib import Path
from runpy import run_path
import sys

ROOT = Path(__file__).resolve().parents[2]
STUDY = "20261210.02-sliding-tube-crane"
BASE = ROOT / "viz/20261209.13-upper-north-brace"
RELEASE = "20261210.04-accepted-sliding-tube-crane"
CONFIG = json.loads((ROOT / "data/model/accepted-crane.json").read_text())
STATE_NAMES = ("deployed", "stowed", "static")
ANALYSES = {
    "first": (False, 20_000, 24, "analysis.json"),
    "second": (True, 20_000, 12, "analysis-second-order.json"),
    "soft-first": (False, 5_000, 24, "analysis-soft-deck-linear.json"),
    "soft-second": (True, 5_000, 12, "analysis-soft-deck.json"),
}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def load_plan(study, state):
    d = study["basis_for"](CONFIG["nose_projection_in"], True)
    f, r = d["front_y_in"], d["rear_y_in"]
    tip = d["stowed_tip_y_in"] if state == "stowed" else d["tip_y_in"]
    length = study["LENGTH"]
    tail = tip - length
    hoist = CONFIG["hoist_dead_weight_lb"]
    rigged = CONFIG["crane_payload_lb"] + CONFIG["rigging_live_weight_lb"]
    impact = CONFIG["vertical_impact_allowance"]
    tie = d["crosspiece_weight_each_lb"]
    guides = CONFIG["trolley_and_guide_dead_weight_lb"] / 2
    dead = ((tip - 2, hoist), (tip - 2, tie), (tail + 2, tie if CONFIG["include_rear_tie"] else 0),
            ((tip + tail) / 2, d["tube_weight_lb"]), (r, guides), (f, guides))
    live = ((tip, rigged*(1 + impact) + hoist*impact),)
    if state == "static":
        dead, live = (), ((tip, CONFIG["crane_payload_lb"]),)
    elif state == "stowed":
        live = ()

    def rows(loads):
        total = sum(w for _, w in loads)
        rear_up = sum((y-f)*w for y, w in loads) / (f-r)
        forces = {"front": -(total + rear_up), "rear": rear_up}
        assert math.isclose(sum(forces.values()), -total, abs_tol=1e-8)
        assert math.isclose(forces["front"]*f + forces["rear"]*r,
                            -sum(y*w for y, w in loads), abs_tol=1e-8)
        return forces

    return ({**d, "state": state, "actual_nose_y_in": tip, "actual_tail_y_in": tail,
             "total_modeled_vertical_lb": sum(w for _, w in (*dead, *live))},
            {"D": rows(dead), "H": rows(live)})


def run_state(output, openscad, state, selected):
    study = run_path(str(ROOT/"studies"/STUDY/"run_tubes.py"))
    from accepted_layout import accepted_analysis_model
    from check import continuous_kingposts
    from roof_fascia import solve
    import completion

    cap, AcceptedLoads, *_ = accepted_analysis_model(openscad, upper_north_brace=True)
    cap.frame.version = "accepted-sliding-tube-crane-20261210"
    basis, forces = load_plan(study, state)
    z = cap.fascia_soffit + cap.girder_section.d / 2
    points = {}
    for member, stations in basis["reactions_on_building"].items():
        points[member] = {}
        for row, p in stations.items():
            node = completion._split(cap.frame, member, (p["x"], p["y"], z), f"{member} crane {row}")
            points[member][row] = node

    class CraneLoads(AcceptedLoads):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, brace_mesh=mesh if second else None, **kwargs)
            continuous_kingposts(cap, self.model)
            for row_nodes in points.values():
                for row, node in row_nodes.items():
                    for case, values in forces.items():
                        self._point(node, "FY", values[row] / 2, case)

    installed_dead = -sum(forces["D"].values())
    working_live = -sum(forces["H"].values())
    for key in selected:
        second, deck, mesh, filename = ANALYSES[key]
        print(f"{state} / {key}: equipment dead {installed_dead:.1f} lb, crane live {working_live:.1f} lb", flush=True)
        result = solve(cap, second_order=second, deck_shear=deck, mesh=mesh,
                       load_builder=CraneLoads, roof_live_share=False)
        assert result["stable"] and set(result["members"]) == set(json.loads((BASE/"analysis.json").read_text())["members"])
        assert max(abs(v) for case in result["force_balance_residual_lb_pynite_xyz"].values() for v in case) < .2
        assert math.isclose(result["applied"].get("H", {}).get("fy", 0), -working_live, abs_tol=.051)
        result["crane"] = dict(state=state, dead_weight_lb=installed_dead, live_vertical_lb=working_live,
                               row_loads_on_building_lb=forces, work_points=points,
                               reach_in=basis["tip_reach_past_posts_in"],
                               nose_y_in=basis["actual_nose_y_in"])
        prefix = "" if state == "deployed" else f"{state}-"
        write_json(output / f"{prefix}{filename}", result)
        print(max((rec["dcr"], n) for n, rec in result["members"].items()),
              min(result.get("elastic_buckling_factors", {"none": 0}).values()), flush=True)


def finish_release(output):
    from accepted_crane_view import build_view

    static = json.loads((output/"static-analysis.json").read_text())
    deployed = json.loads((output/"analysis-second-order.json").read_text())
    stowed = json.loads((output/"stowed-analysis-second-order.json").read_text())
    geometry = json.loads((BASE/"geometry.json").read_text())
    study = run_path(str(ROOT/"studies"/STUDY/"run_tubes.py"))
    dimensions = study["basis_for"](CONFIG["nose_projection_in"], False)
    visual = dict(leg_length_in=study["LENGTH"],
                  stations=dimensions["reactions_on_building"],
                  deployment_stroke_in=dimensions["stroke_in"])
    for stations in visual["stations"].values():
        for station in stations.values():
            del station["force_z_lb"]
    geometry.update(frame_version=deployed["frame_version"],
                    status="accepted layout with sliding-tube crane; preliminary analysis",
                    crane={**CONFIG, "geometry": visual, "positions": {
                        state: result["crane"] for state, result in
                        (("stowed", stowed), ("deployed", deployed), ("static", static))}})
    write_json(output/"geometry.json", geometry)
    build_view(output, ROOT, STUDY, deployed, stowed, CONFIG["include_rear_tie"])


def build_accepted(openscad, output):
    output.mkdir(parents=True, exist_ok=True)
    for state in STATE_NAMES:
        run_state(output, openscad, state, ("first",) if state == "static" else ANALYSES)
    finish_release(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--state", choices=STATE_NAMES)
    parser.add_argument("--finish", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.finish:
        finish_release(args.output)
    elif args.state:
        run_state(args.output, args.openscad, args.state, ("first",) if args.state == "static" else ANALYSES)
    else:
        build_accepted(args.openscad, args.output)


if __name__ == "__main__":
    main()
