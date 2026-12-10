#!/usr/bin/env python3
"""Load the deployed crane at its geometric tip and solve the accepted garage."""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "viz" / HERE.name
MODEL_FILES = ROOT / "viz/20261209.13-upper-north-brace"
CRANE = ROOT / "studies/20261209.14-rolling-cantilever-hoist/build.py"
TIP_LB = 2000.0
ISOLATED = "Crane only"
# Display-section sensitivity only. The red boom has no selected steel section.
BOOM_FLANGE_WIDTH, BOOM_FLANGE_THICKNESS = 6.0, 0.5
BOOM_WEB_THICKNESS, BOOM_WEB_DEPTH = 0.49, 7.0
BOOM_DEPTH = BOOM_WEB_DEPTH + 2 * BOOM_FLANGE_THICKNESS
STEEL_E_PSI = 29e6

RUNS = {
    "first-order": (False, 20_000, 24, "analysis.json"),
    "second-order": (True, 20_000, 12, "analysis-second-order.json"),
    "soft-first-order": (False, 5_000, 24, "analysis-soft-deck-linear.json"),
    "soft-second-order": (True, 5_000, 12, "analysis-soft-deck.json"),
}


def load_basis():
    # Share the dimensions without importing ReportLab into the solver runtime.
    from runpy import run_path
    return run_path(str(CRANE))


def crane_demand(geometry):
    front = geometry["FRONT_DEPLOYED"]
    rear, tail, tip, outer_hook = geometry["stations"](front)
    span, overhang = front - rear, tip - front
    rear_force = TIP_LB * overhang / span
    front_force = TIP_LB + rear_force
    stations = {}
    for name, x in (("Cross W girder", geometry["XW"]), ("Cross E girder", geometry["XE"])):
        stations[name] = {
            "front": dict(x=x, y=front, force_z_lb=-front_force / 2),
            "rear": dict(x=x, y=rear, force_z_lb=rear_force / 2),
        }
    assert math.isclose(sum(d["force_z_lb"] for beam in stations.values() for d in beam.values()), -TIP_LB)
    assert math.isclose(sum(d["force_z_lb"] * d["y"] for beam in stations.values() for d in beam.values()),
                        -TIP_LB * tip)
    flange = BOOM_FLANGE_THICKNESS
    inertia = (2 * BOOM_FLANGE_WIDTH * (flange**3 / 12 + flange * ((BOOM_DEPTH - flange)/2)**2)
               + BOOM_WEB_THICKNESS * BOOM_WEB_DEPTH**3 / 12)
    boom = dict(display_section_I_in4=inertia, steel_E_psi=STEEL_E_PSI,
                gross_bending_stress_psi=TIP_LB * overhang * BOOM_DEPTH / (2 * inertia),
                tip_deflection_from_boom_bending_in=TIP_LB * overhang**2 * (span + overhang)
                / (3 * STEEL_E_PSI * inertia))
    return dict(tip_load_lb=TIP_LB, tip_y_in=tip, outer_hook_y_in=outer_hook, tail_y_in=tail,
                front_y_in=front, rear_y_in=rear, wheelbase_in=span, tip_overhang_in=overhang,
                x_in=geometry["XC"], tip_reach_past_north_posts_in=tip-geometry["NORTH_FACE"],
                boom_front_moment_lb_ft=TIP_LB * overhang / 12,
                front_crossmember_bending_lb_ft=front_force * (geometry["XE"] - geometry["XW"]) / 48,
                rear_crossmember_bending_lb_ft=rear_force * (geometry["XE"] - geometry["XW"]) / 48,
                trial_boom=boom, reactions_on_building=stations)


def governing_mode(model, factors):
    """Report mode shape at the governing elastic multiplier, normalized by peak translation."""
    from Pynite import Analysis
    from scipy.sparse.linalg import LinearOperator, eigsh, splu

    case = min(factors, key=factors.get)
    free, _, _ = Analysis._partition_D(model)

    def free_dofs(matrix):
        return matrix.tocsc()[free, :][:, free].tocsc()

    elastic = free_dofs(model.Ke(case, check_stability=False))
    geometric = free_dofs(model.Kg(case, first_step=False))
    inverse = LinearOperator(elastic.shape, matvec=splu(elastic).solve)
    start = np.random.default_rng(22).normal(size=elastic.shape[0])
    values, vectors = eigsh(-geometric, k=1, M=elastic, Minv=inverse, which="LA", v0=start, tol=1e-6)
    assert math.isclose(1 / values[0], factors[case], rel_tol=1e-5)
    mode = np.zeros(6 * len(model.nodes))
    mode[free] = vectors[:, 0]
    largest = sorted(((float(np.linalg.norm(mode[6*n.ID:6*n.ID+3])), n.name)
                      for n in model.nodes.values()), reverse=True)[:12]
    return dict(combo=case, multiplier=factors[case],
                peak_translation_nodes=[dict(node=n, translation_relative_to_peak=v/largest[0][0])
                                        for v, n in largest])


def solve_study(cap, accepted_loads, demand, name, *, baseline=False, mesh_override=None, additional_members=()):
    from roof_fascia import solve
    import coupled_roof as roof

    second, deck, mesh, reference = RUNS[name]
    mesh = mesh_override or mesh

    class CraneLoads(accepted_loads):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, brace_mesh=mesh if second else None, **kwargs)
            self.probes = {}
            for member, ends in demand["reactions_on_building"].items():
                z = cap.fascia_soffit + cap.girder_section.d / 2
                for row, station in ends.items():
                    x, y = station["x"], station["y"]
                    node = f"{member} crane {row}"
                    point = roof.frame.to_fe((x, y, z))
                    if node in self.model.nodes:
                        existing = self.model.nodes[node]
                        assert math.dist((existing.X, existing.Y, existing.Z), point) < 1e-7
                    else:
                        self.model.add_node(node, *point)
                    if not baseline:
                        self._point(node, "FY", station["force_z_lb"], "H")
                    self.probes[node] = (member, row)
            fascia_probe = f'Fascia at {demand["x_in"]:g},268'
            assert math.isclose(self.model.nodes[fascia_probe].Y, z)
            self.probes[fascia_probe] = ("R-W4", "door center")
            CraneLoads.instance = self

    loaded = demand.get("total_modeled_vertical_lb", demand["tip_load_lb"])
    print(f"{name} ({0 if baseline else loaded:,.0f} lb total crane case)", flush=True)
    result = solve(cap, second_order=second, deck_shear=deck, mesh=mesh,
                   load_builder=CraneLoads, roof_live_share=False)
    assert result["stable"]
    accepted_members = json.loads((MODEL_FILES / reference).read_text())["members"]
    assert set(result["members"]) == (set(accepted_members) | set(additional_members))
    assert max(abs(v) for case in result["force_balance_residual_lb_pynite_xyz"].values() for v in case) < .2
    if not baseline:
        assert math.isclose(result["applied"]["H"]["fy"], -loaded, abs_tol=.051)
    builder = CraneLoads.instance
    model = builder.model

    def probe(case):
        return {node: float(model.nodes[node].DY[case]) for node in builder.probes}

    combined = "S2 D+L"
    result["crane_stations_vertical_in_D_plus_L_plus_H"] = probe(combined)
    result["base_vertical_reactions_lb_D_plus_L_plus_H"] = {
        n.name: float(n.RxnFY[combined]) for n in model.nodes.values() if n.support_DY
    }
    if not second:
        result["governing_elastic_mode"] = governing_mode(model, result["elastic_buckling_factors"])
    if not second and not baseline:
        model.add_load_combo(ISOLATED, {"H": 1.0}, combo_tags=[ISOLATED])
        model.analyze_linear(combo_tags=[ISOLATED], check_stability=True)
        isolated = probe(ISOLATED)
        force_residual = np.zeros(3)
        moment_residual = np.zeros(3)
        for node in model.nodes.values():
            # Measure about the global origin in PyNite coordinates.
            force = np.array([getattr(node, f"RxnF{axis}").get(ISOLATED, 0.0) for axis in "XYZ"])
            moment = np.array([getattr(node, f"RxnM{axis}").get(ISOLATED, 0.0) for axis in "XYZ"])
            force[1] += sum(load for direction, load, case in node.NodeLoads if direction == "FY" and case == "H")
            force_residual += force
            moment_residual += moment + np.cross([node.X, node.Y, node.Z], force)
        assert max(abs(force_residual)) < .2 and max(abs(moment_residual)) < 20
        def row_movement(row):
            values = [isolated[node] for node, (_, station) in builder.probes.items()
                      if station.split()[0] == row]
            return sum(values) / len(values)

        front, rear = row_movement("front"), row_movement("rear")
        tip_due_to_runways = front + (front - rear) * demand["tip_overhang_in"] / demand["wheelbase_in"]
        result["crane_only"] = dict(
            tip_vertical_from_runway_motion_in=tip_due_to_runways,
            tip_vertical_with_trial_boom_flex_in=tip_due_to_runways
            - demand["trial_boom"]["tip_deflection_from_boom_bending_in"],
            station_vertical_in=isolated,
            base_vertical_reactions_lb={n.name: float(n.RxnFY[ISOLATED])
                                        for n in model.nodes.values() if n.support_DY},
            force_residual_lb=force_residual.tolist(), moment_residual_lb_in=moment_residual.tolist())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--only", nargs="+", choices=RUNS, default=list(RUNS))
    parser.add_argument("--baseline", action="store_true", help="Verify the load-station mesh against the unloaded frame")
    parser.add_argument("--mesh", type=float, help="Override the maximum cap finite-element length")
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    geometry = load_basis()
    demand = crane_demand(geometry)
    sys.path.insert(0, str(ROOT / "src/garage-openscad"))
    # The study is also named build.py. Import the accepted builder only after
    # the crane's geometry constants have been evaluated.
    from accepted_layout import accepted_analysis_model

    cap, accepted_loads, *_ = accepted_analysis_model(args.openscad, upper_north_brace=True)
    args.output.mkdir(parents=True, exist_ok=True)
    if not args.baseline:
        (args.output / "crane-load.json").write_text(json.dumps(demand, indent=2, allow_nan=False) + "\n")
    for name in args.only:
        result = solve_study(cap, accepted_loads, demand, name, baseline=args.baseline, mesh_override=args.mesh)
        prefix = "unloaded-" if args.baseline else ""
        (args.output / f"{prefix}{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(name, max((r["dcr"], m, r["combo"]) for m, r in result["members"].items()), flush=True)


if __name__ == "__main__":
    main()
