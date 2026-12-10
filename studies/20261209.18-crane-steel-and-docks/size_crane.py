#!/usr/bin/env python3
"""Screen a W8×24 boom, W10×22 crossmembers and four deployed docking stations."""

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
from run import ISOLATED, RUNS, crane_demand, load_basis, solve_study

PAYLOAD, RIGGING, HOIST = 2000, 100, 150
IMPACT = 1.25
TRUCKS_AND_MOVING_HARDWARE = 250
LOAD_FACTOR = 1.6
SHARE = 0.60
# AISC Shapes Database v16.0, imperial properties.
BOOM = dict(shape="W8×24", lb_per_ft=24, Ix=82.7, Sx=20.9, Zx=23.1, ry=1.61, J=.346,
            rts=1.83, ho=7.53)
BRIDGE = dict(shape="W10×22", lb_per_ft=22, Ix=118, Sx=23.2, Zx=26, ry=1.33)
E_PSI, FY_PSI = 29e6, 50e3
FRONT_TARGET, REAR_TARGET, HORIZONTAL_TARGET = 6000, 3000, 1000


def major_axis_screen(shape, moment_lb_ft, lb_in):
    """AISC F2, Cb=1. Compression flange must be laterally and torsionally restrained at brace points."""
    elastic_modulus, yield_stress = E_PSI, FY_PSI
    lp = 1.76 * shape["ry"] * math.sqrt(elastic_modulus / yield_stress)
    mp = yield_stress * shape["Zx"]
    if lb_in <= lp:
        mn = mp
    else:
        ratio = shape["J"] / (shape["Sx"] * shape["ho"])
        term = .7 * yield_stress / elastic_modulus
        lr = 1.95 * shape["rts"] / term * math.sqrt(ratio + math.sqrt(ratio**2 + 6.76 * term**2))
        assert lb_in < lr
        mn = mp - (mp - .7 * yield_stress * shape["Sx"]) * (lb_in - lp) / (lr - lp)
    resistance = .9 * mn / 12
    return dict(screen_unbraced_length_in=lb_in, Lp_in=lp,
                moment_lb_ft=moment_lb_ft, resistance_lb_ft=resistance, ratio=moment_lb_ft/resistance)


def loads_for(geometry, west_share):
    demand = crane_demand(geometry)
    gauge = geometry["XE"] - geometry["XW"]
    a, span = demand["tip_overhang_in"], demand["wheelbase_in"]
    boom_length = demand["tip_y_in"] - demand["tail_y_in"]
    boom_weight = BOOM["lb_per_ft"] * boom_length / 12
    bridge_weight = BRIDGE["lb_per_ft"] * gauge / 12
    row_weight = bridge_weight + TRUCKS_AND_MOVING_HARDWARE / 2
    p = (PAYLOAD + RIGGING + HOIST) * IMPACT
    loads = [
        (demand["tip_y_in"], p),
        ((demand["tail_y_in"] + demand["tip_y_in"]) / 2, boom_weight),
        (demand["front_y_in"], row_weight),
        (demand["rear_y_in"], row_weight),
    ]
    payload_sum = sum(weight for _, weight in loads)
    rear_up = sum((y - demand["front_y_in"]) * weight for y, weight in loads) / span
    front_down = payload_sum + rear_up
    for name, share in (("Cross W girder", west_share), ("Cross E girder", 1-west_share)):
        rows = demand["reactions_on_building"][name]
        rows["front"]["force_z_lb"] = -front_down * share
        rows["rear"]["force_z_lb"] = rear_up * share
    all_forces = [r for rows in demand["reactions_on_building"].values() for r in rows.values()]
    assert math.isclose(sum(r["force_z_lb"] for r in all_forces), -payload_sum)
    assert math.isclose(sum(r["y"]*r["force_z_lb"] for r in all_forces),
                        -sum(y*weight for y,weight in loads))
    # At the boom root use only forces on the overhang, including its distributed weight.
    boom_uniform = boom_weight / boom_length
    root_moment = p * a + boom_uniform * a*a / 2
    inertia = BOOM["Ix"]
    demand["trial_boom"] = {
        "section": BOOM["shape"],
        "tip_deflection_from_boom_bending_in": (
            p*a*a*(span+a)/3 + boom_uniform*a**3*(a/8+span/6)
            - boom_uniform*span**3*a/24 + boom_uniform*(boom_length-span-a)**2*span*a/12
        )/(E_PSI*inertia),
    }
    demand.update(total_modeled_vertical_lb=payload_sum, west_share=west_share,
                  service_front_row_down_lb=front_down, service_rear_row_up_lb=rear_up)
    screens = {
        # Use twice the 54-inch overhang as a sensitivity with the root torsionally restrained.
        "boom": major_axis_screen(BOOM, LOAD_FACTOR * root_moment/12, 2*a),
        # A central point load governs the moment for a fixed row resultant on this span.
        "front_crossmember": major_axis_screen(BRIDGE, LOAD_FACTOR*front_down*gauge/48, gauge),
        "rear_crossmember": major_axis_screen(BRIDGE, LOAD_FACTOR*rear_up*gauge/48, gauge),
    }
    controls = dict(front_station_factored_lb=LOAD_FACTOR * SHARE * front_down,
                    rear_station_factored_lb=LOAD_FACTOR * SHARE * rear_up,
                    rear_station_without_credit_for_gear_weight_lb=LOAD_FACTOR*SHARE*p*a/span,
                    minimum_front_vertical_target_lb=FRONT_TARGET,
                    minimum_rear_vertical_target_lb=REAR_TARGET,
                    horizontal_target_each_axis_lb=HORIZONTAL_TARGET)
    assert controls["front_station_factored_lb"] < FRONT_TARGET
    assert controls["rear_station_without_credit_for_gear_weight_lb"] < REAR_TARGET
    factored_pin_force = math.hypot(FRONT_TARGET, HORIZONTAL_TARGET, HORIZONTAL_TARGET)
    pin_diameter, pin_span, ear, tongue = 1.0, 1.25, .375, .50
    area, modulus = math.pi*pin_diameter**2/4, math.pi*pin_diameter**3/32
    pin_bending = factored_pin_force*pin_span/(4*modulus)
    pin_shear = factored_pin_force/(2*area)
    controls["pin_detail_screen"] = dict(
        trial_pin_diameter_in=pin_diameter, trial_ear_bearing_centers_max_in=pin_span,
        trial_ear_thickness_in=ear, trial_tongue_thickness_in=tongue,
        pin_elastic_bending_psi=pin_bending, pin_average_double_shear_psi=pin_shear,
        each_ear_projected_bearing_psi=factored_pin_force/(2*ear*pin_diameter),
        tongue_projected_bearing_psi=factored_pin_force/(tongue*pin_diameter))
    return demand, dict(impact_trial=IMPACT, payload_lb=PAYLOAD, rigging_lb=RIGGING,
                        trolley_and_hoist_lb=HOIST, bridge_weight_each_lb=bridge_weight,
                        moving_trucks_and_other_hardware_lb=TRUCKS_AND_MOVING_HARDWARE,
                        amplified_tip_lb=p, boom_weight_lb=boom_weight, moment_screens=screens,
                        docking_targets=controls)


def runway_joint_forces(builder):
    # Capture the isolated added crane demand coming out of each runway at its web-axis joints.
    result = {}
    for name in ("Cross W girder", "Cross E girder"):
        pieces = [builder.model.members[key] for key in builder.index[name]]
        ends = {}
        for location, element, sl in (("south", pieces[0], 1), ("north", pieces[-1], 7)):
            global_force = (element.T().T @ element.F(ISOLATED))[sl,0]
            ends[location] = float(-global_force)
        result[name] = ends
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--case", choices=("center", "west", "east"), required=True)
    parser.add_argument("--only", nargs="+", choices=RUNS, default=list(RUNS))
    args = parser.parse_args()
    geom = load_basis()
    west_share = {"center": .5, "west": SHARE, "east": 1-SHARE}[args.case]
    demand, sizing = loads_for(geom, west_share)
    cap, load_builder, *_ = accepted_analysis_model(args.openscad, upper_north_brace=True)

    class DockLoads(load_builder):
        def __init__(self, *positional, **keywords):
            super().__init__(*positional, **keywords)
            continuous_kingposts(cap, self.model)
            DockLoads.instance = self

    OUT.mkdir(exist_ok=True)
    for name in args.only:
        result = solve_study(cap, DockLoads, demand, name)
        if not RUNS[name][0]:
            result["runway_end_vertical_forces_on_building_lb"] = runway_joint_forces(DockLoads.instance)
        result["crane_load_basis"] = demand
        result["crane_sizing"] = sizing
        (OUT / f"{args.case}-{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(name, args.case, result.get("governing_elastic_mode", {}).get("multiplier"),
              max((rec["dcr"], n) for n, rec in result["members"].items()), flush=True)


if __name__ == "__main__":
    main()
