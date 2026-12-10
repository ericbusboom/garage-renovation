#!/usr/bin/env python3
"""Apply the pivot, sheave and winch reactions to the full accepted garage."""

import argparse
import json
import math
from pathlib import Path
import sys

from kinematics import ANGLE, OUT, ROOT, X, calculate, cross, sub

sys.path[:0]=[str(ROOT/"src/garage-openscad"),
              str(ROOT/"studies/20261209.11-roof-deck-bracing"),
              str(ROOT/"studies/20261209.08-w-beam-roof-fascia")]
from accepted_layout import accepted_analysis_model
import completion
import frame
from check import continuous_kingposts
from roof_fascia import solve

BASELINE=ROOT/"viz/20261209.13-upper-north-brace/analysis.json"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side",required=True,choices=("outside","inside"))
    parser.add_argument("--openscad",default="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
    parser.add_argument("--refine-soft-second",type=float,
                        help="Run only the softer-deck second-order case with this mesh size.")
    args=parser.parse_args()
    case=calculate(ANGLE if args.side=="outside" else -ANGLE,True)
    cap, accepted, *_ = accepted_analysis_model(args.openscad,upper_north_brace=True)
    z=cap.fascia_soffit+cap.girder_section.d/2
    nodes={"sheave":completion._split(cap.frame,"R-W4",(X,268.,z),"Frame sheave work point"),
           "winch":completion._split(cap.frame,"CT.top",(X,71.,z),"Frame winch work point"),
           "west pivot":"N1.top",
           "east pivot":"N-M.door.foot"}
    assert all(n in cap.frame.nodes for n in nodes.values())

    configurations=(("first",20_000,24),("second",20_000,12),
                    ("soft-first",5_000,24),("soft-second",5_000,12))
    if args.refine_soft_second:
        configurations=(("soft-second",5_000,args.refine_soft_second),)
    for order, deck, mesh in configurations:
        second=order.endswith("second")

        class DoorLoads(accepted):
            def __init__(self,*positional,**keywords):
                super().__init__(*positional,brace_mesh=mesh if second else None,**keywords)
                continuous_kingposts(cap,self.model)
                for name,load in case["attachments"].items():
                    node=nodes[name]
                    axis=cap.frame.xyz(node)
                    force=load["force_lb"]
                    couple=cross(sub(load["point_in"],axis),force)
                    for direction,value in zip(("FX","FY","FZ"),frame.to_fe(force)):
                        self._point(node,direction,value,"H")
                    for direction,value in zip(("MX","MY","MZ"),frame.to_fe(couple)):
                        self._point(node,direction,value,"H")

        print(args.side,order,flush=True)
        result=solve(cap,second_order=second,deck_shear=deck,mesh=mesh,
                     load_builder=DoorLoads,roof_live_share=False)
        assert result["stable"]
        assert set(result["members"])==set(json.loads(BASELINE.read_text())["members"])
        assert math.isclose(result["applied"]["H"]["fy"],-case["total_vertical_lb"],abs_tol=.051)
        assert max(abs(j) for v in result["force_balance_residual_lb_pynite_xyz"].values() for j in v)<.2
        result["pivot_frame_basis"]=case
        result["building_connection_work_points"]={key:dict(node=node,xyz=cap.frame.xyz(node)) for key,node in nodes.items()}
        suffix=f"-{mesh:g}in" if args.refine_soft_second else ""
        (OUT/f"{args.side}-{order}-order{suffix}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(max((r["dcr"],n) for n,r in result["members"].items()),
              min(result.get("elastic_buckling_factors",{"none":0}).values()),flush=True)


if __name__=="__main__":
    main()
