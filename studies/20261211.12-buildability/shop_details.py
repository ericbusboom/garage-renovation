"""Local component demand indicators, no capacity assigned to assembled joints."""
import numpy as np
from trial import WIDTH,HEIGHT,TAB,RW,U,HEAVY,THIN,SHAPES,POST,s

def tablet(data,wall,pad):
    # Local x runs along beam, y up, z across flange. Test either
    # handedness, return demand magnitudes, no cancellation for offsets.
    x,y,z,m,u,w=np.abs(np.array(data['actions'])).T
    h,t,bolt=9.,.375,.75
    offset=(t+s.tw)/2
    e=TAB-pad
    # Equal direct shear plus any imposed in-plane bolt group moment.
    shear=np.hypot(x/3+w/6,y/3)
    pull=z/3+(m+y*offset)/6
    area=np.pi*bolt**2/4
    group=shear/(.75*54000*area)+pull/(.75*90000*area)
    # Conservative shortest clear ligament in either direction.
    clear=1.5-.8125/2
    bearing=shear/(.75*min(1.2*clear,2.4*bolt)*min(s.tw*65000,t*58000))
    # Rectangular root, including plate eccentricity from web center.
    strong=w+y*e
    weak=u+z*e+x*offset
    root=x/(h*t)+6*strong/(t*h*h)+6*weak/(h*t*t)
    # Supplemental out-of-plane strip at the most loaded bolt row.
    local=6*e*pull/(3*t*t)
    wall_load=x/h+6*strong/h**2
    bare=1.5*wall_load*(5-2*wall)/wall**2
    # Reactions at the two vertical edges. Include the normal-force couple
    # from the plate weak moment. No load spreading beyond the tab height.
    edge=wall_load/2+weak/(WIDTH*h)
    span=(5-wall-WIDTH)/2
    face=6*edge*span/wall**2 if pad else bare
    pad_stress=1.5*wall_load*WIDTH/pad**2 if pad else np.zeros_like(face)
    return dict(bolt_shear_lb=shear,bolt_pull_lb=pull,bolt_sum=group,bearing=bearing,
                root_ksi=root/1000,row_ksi=local/1000,plate_ksi=pad_stress/1000,
                tube_strip_ksi=face/1000,edge_lb_in=edge,root_mz_lbin=strong,root_my_lbin=weak)

def seat(data):
    # Outer square line group on HSS. Two longitudinal lines below the
    # plate at the W flange edges. Demand only, including post torque.
    x,y,z,m,u,w=np.abs(np.array(data['actions'])).T
    b=5
    post_normal=x/(4*b)+.75*(u+w)/b**2
    post_shear=np.hypot(y,z)/(4*b)+m*b/np.sqrt(2)/(4*b**3/3)
    # Line demands at plate edges, shift moments across nominal half inch.
    width,length=s.b,5.75
    throat_normal=x/(2*length)+(w+.5*y)/(width*length)+3*(u+.5*z)/length**2
    J=2*length*(width**2/4+length**2/12)
    throat_shear=np.hypot(y,z)/(2*length)+m*np.hypot(width,length)/(2*J)
    return dict(post_line_lb_in=np.hypot(post_normal,post_shear),
                flange_line_lb_in=np.hypot(throat_normal,throat_shear),
                lip_ksi=6*post_normal*(5-width)/2/.5**2/1000)

def details(info):
    wall=SHAPES[THIN if info['inputs']['tubes']=='all' else HEAVY].t
    out={}
    for name,d in info['connections'].items():
        if '.tab.' in name:
            out[name]=tablet(d,wall,info['inputs'].get('backing',0.))
        if name in {k+'.seat' for k in POST}:
            out[name]=seat(d)
    return out
