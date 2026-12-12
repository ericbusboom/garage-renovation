"""Direct substitutions in accepted solids. Report clashes and lost bearings, never cut to fit."""
import json
import sys
from base64 import b64decode
import numpy as np
import manifold3d as mf
from screen import SHAPES
from accepted_frame import read, unpack, OUT, cad


def box(size,center):
    return mf.Manifold.cube(size,center=True).translate(center)


def test():
    assert OUT.name=='20261211.07-accepted-frame'
    g=json.loads((OUT/'geometry.json').read_text())
    mesh=read(OUT)[2]
    solids={n:unpack(mesh[n]) for n in set(g['members'])|g['joint_review']['volumes_in3'].keys()}
    data={}
    for n,shape in [('BE','W12X16'),('R-W1','W12X16'),('R-W1','W12X19')]:
        s=SHAPES[shape]
        xmin,ymin,zmin,xmax,ymax,zmax=solids[n].bounding_box()
        a=(xmax-xmin) if n=='R-W1' else (ymax-ymin)
        m=box([a,s.tw,s.d-2*s.t],[0,0,0])
        for sign in [-1,1]:
            m+=box([a,s.b,s.t],[0,0,sign*(s.d-s.t)/2])
        if n=='BE': m=m.rotate((0,0,90))
        m=m.translate([(xmin+xmax)/2,(ymin+ymax)/2,(zmin+zmax)/2])
        hits={}
        gaps={}
        for name,obj in sorted(solids.items()):
            if name==n: continue
            volume=(m^obj).volume()
            if volume>.001: hits[name]=round(volume,3)
            if solids[n].min_gap(obj,1)<.001 and (dist:=m.min_gap(obj,2))>.001:
                gaps[name]=round(dist,4)
        data[n+' '+shape]={'new_intersections_in3':hits,'lost_contact_gap_in':gaps}
    # Envelope only. The modeled rollers have no rated wheel geometry.
    old=SHAPES['W8X24']
    z=g['fascia_top_in']-old.d+old.t
    for name,part in mesh.items():
        if part.get('craneRole')!='trolleys':continue
        xyz=np.frombuffer(b64decode(part['p']),'<i4').reshape(-1,3)*(cad.MESH_QUANTUM/25.4)
        x=g['members']['Cross '+name[0]+' girder']['start'][0]
        offsets=sorted(set(np.abs(xyz[np.isclose(xyz[:,2],z),0]-x).round(3)))
        assert offsets==[1.2,3.7]
    assert sum(p.get('craneRole')=='trolleys' for p in mesh.values())==4
    # Keep the accepted top bearing for this dimension check only.
    for size in ('W8X24','W8X21','W8X18','W8X15'):
        s=SHAPES[size]
        data[size]=dict(width_in=s.b,web_in=s.tw,flange_in=s.t,depth_in=s.d,
            underside_change_in=round(old.d-s.d,3),
            trolley_surface_change_in=round(old.d-s.d+s.t-old.t,3),
            overlap_per_roller_in=round(min(s.b/2,3.7)-1.2,3))
    return data


if __name__=='__main__':
    print(json.dumps(test(),indent=2))
