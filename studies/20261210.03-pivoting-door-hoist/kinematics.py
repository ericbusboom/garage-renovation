"""Statics for a floor-pivoted loft lifting frame with two independent hoists."""

from dataclasses import dataclass
import json
from math import cos, dist, isclose, radians, sin
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/"viz"/HERE.name
GEOMETRY=json.loads((ROOT/"viz/20261209.13-upper-north-brace/geometry.json").read_text())
DOOR=GEOMETRY["north_doors"]
X=(DOOR["upper_left_in"]+DOOR["upper_right_in"])/2
Y, Z, H = 265.0, 120.0, 105.0
LENGTH, SPAN = 96.0, 75.0
PIVOT=(X,Y,Z)
SHEAVE=(X,Y,Z+H)
WINCH=(X,71.0,234.285)
ANGLE=28.0
NORTH_FACE=270.5
SECTION_WEIGHT=11.45/12  # lb/in, same HSS4×4×¼ estimate as the sliding-tube trial
FRAME_WEIGHT=SECTION_WEIGHT*(2*LENGTH+SPAN)
CG=(LENGTH**2+SPAN*LENGTH)/(2*LENGTH+SPAN)
PAYLOAD, RIGGING_AND_HOIST, IMPACT = 2000.0, 250.0, 1.25


def add(*vectors):
    return tuple(map(sum,zip(*vectors)))


def scale(vector,k):
    return tuple(v*k for v in vector)


def sub(a,b):
    return add(a,scale(b,-1))


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def direction(a,b):
    return scale(sub(b,a),1/dist(a,b))


@dataclass(frozen=True)
class Load:
    point: tuple
    force: tuple


def calculate(angle, equipment=False):
    """Quasistatic free-body. The frame line has zero authority at 0 degrees."""
    a=radians(angle)
    point=(X,Y+LENGTH*sin(a),Z+LENGTH*cos(a))
    cg=(X,Y+CG*sin(a),Z+CG*cos(a))
    lift=(PAYLOAD+RIGGING_AND_HOIST)*IMPACT if equipment else PAYLOAD
    frame=FRAME_WEIGHT if equipment else 0.
    payload_force=(0.,0.,-lift)
    frame_force=(0.,0.,-frame)
    arm=dist(point,SHEAVE)
    # At upright use the limit for display. There is no finite moment arm at dead center.
    tension=(lift+frame*CG/LENGTH)*arm/H
    on_frame=scale(direction(point,SHEAVE),tension)
    at_win=scale(direction(WINCH,SHEAVE),tension)
    at_sheave=scale(add(direction(SHEAVE,WINCH),direction(SHEAVE,point)),tension)
    pivot_total=add(on_frame,payload_force,frame_force)
    attachments={
        "sheave":Load(SHEAVE,at_sheave),
        "winch":Load(WINCH,at_win),
        "west pivot":Load((X-SPAN/2,Y,Z),scale(pivot_total,.5)),
        "east pivot":Load((X+SPAN/2,Y,Z),scale(pivot_total,.5)),
    }
    assert all(abs(v)<1e-7 for v in sub(add(*(p.force for p in attachments.values())),add(payload_force,frame_force)))
    net_moment=add(*(cross(p.point,p.force) for p in attachments.values()))
    gravity_moment=add(cross(point,payload_force),cross(cg,frame_force))
    assert all(isclose(a,b,abs_tol=1e-7) for a,b in zip(net_moment,gravity_moment))
    return dict(angle_deg=angle,equipment=equipment,crown_in=point,frame_center_of_mass_in=cg,
                crown_load_lb=lift,frame_weight_lb=frame,total_vertical_lb=lift+frame,
                closing_line_lb=tension,closing_line_length_in=arm,
                frame_line_moment_arm_in=H*LENGTH*abs(sin(a))/arm,
                holding_torque_lb_ft=abs(gravity_moment[0]-(cross(PIVOT,add(payload_force,frame_force))[0]))/12,
                attachments={k:dict(point_in=v.point,force_lb=v.force) for k,v in attachments.items()})


if __name__=="__main__":
    summary=dict(pivot_in=PIVOT,sheave_in=SHEAVE,winch_in=WINCH,frame_height_in=LENGTH,
                 frame_width_in=SPAN,door_post_face_y_in=NORTH_FACE,
                 cases=[calculate(a,e) for a in (ANGLE,0,-ANGLE) for e in (False,True)])
    (OUT/"frame-kinematics.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
