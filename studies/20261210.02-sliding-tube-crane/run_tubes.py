#!/usr/bin/env python3
"""Screen a two-rail sliding HSS frame with a 2,000 lb nose load."""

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
from run import ISOLATED, RUNS, load_basis, solve_study
from sections import hss_square

LENGTH, HEEL, FRONT = 96.0, 6.0, 258.0
STOWED_TIP = 264.5
IMPACT, PAYLOAD, TIP_GEAR, GUIDE_GEAR = 1.25, 2000.0, 250.0, 200.0
SECTION = hss_square(4, .25)
E, FY = 29e6, 50e3
GUIDE_HALF = 1.5


def basis_for(reach, with_equipment):
    g = load_basis()
    tip = g["NORTH_FACE"] + reach
    tail = tip - LENGTH
    rear = tail + HEEL
    span, overhang = FRONT - rear, tip - FRONT
    gauge = g["XE"] - g["XW"]
    weight_per_in = SECTION.weight/12
    tube_weight = 2*LENGTH*weight_per_in if with_equipment else 0
    cross_weight = gauge*weight_per_in if with_equipment else 0
    guide_row_weight = GUIDE_GEAR/2 if with_equipment else 0
    live_tip = (PAYLOAD+TIP_GEAR)*IMPACT if with_equipment else PAYLOAD
    loads = ((tip, live_tip), (tip-2, cross_weight), (tail+2, cross_weight),
             ((tip+tail)/2, tube_weight), (rear, guide_row_weight), (FRONT, guide_row_weight))
    load_sum = sum(weight for _,weight in loads)
    rear_up = sum((y-FRONT)*weight for y,weight in loads)/span
    front_down = load_sum + rear_up
    stations = {name:{"front":dict(x=x, y=FRONT, force_z_lb=-front_down/2),
                      "rear":dict(x=x, y=rear, force_z_lb=rear_up/2)}
                for name,x in (("Cross W girder",g["XW"]),("Cross E girder",g["XE"]))}
    forces = [s for pair in stations.values() for s in pair.values()]
    assert math.isclose(sum(s["force_z_lb"] for s in forces), -load_sum)
    assert math.isclose(sum(s["force_z_lb"]*s["y"] for s in forces), -sum(y*w for y,w in loads))
    assert rear-GUIDE_HALF >= tail+4
    assert STOWED_TIP-4 > FRONT+GUIDE_HALF
    assert STOWED_TIP < g["INNER_DOOR"]
    # Distributed leg weight and a nose point give a conservative elastic bending
    # estimate; rear tie weight is ignored as a counteracting force in this screen.
    q = tube_weight/LENGTH/2
    p = (live_tip+cross_weight)/2
    root = (p*overhang+q*overhang**2/2)
    deflection = (p*overhang**2*(span+overhang)/3
                  +q*overhang**3*(overhang/8+span/6)
                  -q*span**3*overhang/24 + q*HEEL**2*span*overhang/12)/(E*SECTION.Iz)
    # Use first yield as the member screen; welds, HSS wall and guides are separate.
    section_resistance = .9 * FY * SECTION.Sz/12
    return dict(x_in=g["XC"], tip_load_lb=PAYLOAD, tip_y_in=tip, tail_y_in=tail,
                front_y_in=FRONT, rear_y_in=rear, wheelbase_in=span, tip_overhang_in=overhang,
                tip_reach_past_posts_in=reach, nose_pickup_y_in=tip-2,
                stowed_tip_y_in=STOWED_TIP, stroke_in=tip-STOWED_TIP,
                total_modeled_vertical_lb=load_sum, front_pair_down_lb=front_down, rear_pair_up_lb=rear_up,
                reactions_on_building=stations, tip_group_lb=live_tip, tube_weight_lb=tube_weight,
                crosspiece_weight_each_lb=cross_weight, estimated_guide_gear_lb=2*guide_row_weight,
                trial_boom=dict(section="HSS4×4×¼", Ix_in4=SECTION.Iz, Sx_in3=SECTION.Sz,
                    tip_deflection_from_boom_bending_in=deflection,
                    tip_deflection_from_front_crosshead_in=live_tip*gauge**3/(48*E*SECTION.Iz),
                    factored_leg_moment_lb_ft=1.6*root/12,
                    factored_front_crosshead_moment_lb_ft=1.6*live_tip*gauge/48,
                    first_yield_screen_lb_ft=section_resistance,
                    factor_leg_bending=1.6*root/12/section_resistance))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reach",type=int,choices=(36,48),required=True)
    parser.add_argument("--equipment",action="store_true")
    parser.add_argument("--only",nargs="+",choices=RUNS,default=list(RUNS))
    parser.add_argument("--openscad",default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    args = parser.parse_args()
    d = basis_for(args.reach,args.equipment)
    cap, accepted, *_ = accepted_analysis_model(args.openscad,upper_north_brace=True)
    z = cap.fascia_soffit+cap.girder_section.d/2
    for member, pairs in d["reactions_on_building"].items():
        for row, point in pairs.items():
            completion._split(cap.frame,member,(point["x"],point["y"],z),f"{member} crane {row}")

    class SlidingLoads(accepted):
        def __init__(self,*positional,**keywords):
            super().__init__(*positional,**keywords)
            continuous_kingposts(cap,self.model)
            SlidingLoads.instance = self

    for combination in args.only:
        result=solve_study(cap,SlidingLoads,d,combination)
        if not RUNS[combination][0]:
            builder=SlidingLoads.instance
            for name in d["reactions_on_building"]:
                pieces = [builder.model.members[key] for key in builder.index[name]]
                reactions = {location:float(-(elm.T().T@elm.F(ISOLATED))[i,0])
                             for location,elm,i in (("south",pieces[0],1),("north",pieces[-1],7))}
                result["crane_only"].setdefault("runway_end_vertical_lb",{})[name]=reactions
            result["crane_only"]["tip_vertical_with_trial_boom_and_crosshead_flex_in"]=(
                result["crane_only"]["tip_vertical_with_trial_boom_flex_in"]
                - d["trial_boom"]["tip_deflection_from_front_crosshead_in"])
        result["sliding_frame_basis"]=d
        kind="equipment" if args.equipment else "static"
        (OUT/f"{args.reach}-{kind}-{combination}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(args.reach,kind,combination,max((m["dcr"],n) for n,m in result["members"].items()),
              result.get("governing_elastic_mode",{}).get("multiplier"),flush=True)


if __name__ == "__main__":
    main()
