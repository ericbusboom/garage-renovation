"""Reconstruct the eight bracing tubes and sixteen welded gusset fit concepts.

Dimensions here describe display solids only. The connection design including
plates, welds, rotation capacity and erection sequence is still outstanding.
"""
import numpy as np
import manifold3d as mf

M=mf.Manifold
EAST='East shed diagonal'
# Each pair refers to the start and finish work points, not screen orientation.
POSTS={
    'BR-N-1':('W4','N1'), 'BR-N-2':('N1','W4'), 'BR-NU-1':('N-M','N2'),
    'BR-W-2':('W3','W4'), 'W.rear.brace':('W3','W4'),
    'BR-S-1':('S1','E-S2'), 'BR-S-2':('E-S2','S1'), EAST:('E-S3','E-S2')
}
WALL={'HSS3X3X3/16':.1875, 'HSS3X3X1/8':.125, 'HSS2-1/2X2-1/2X1/8':.125}
GAUGE=.25
LAP=6.
RELIEF=.25


def name_for(n,i):
    if n=='BR-NU-1':
        return 'NE brace '+('low' if i==0 else 'top')
    return n+' to '+POSTS[n][i]


def prism(o,u,v,w,limits):
    return M.hull_points(np.array([o+u*a+v*b+w*c for a in limits[0]
                                   for b in limits[1] for c in limits[2]]))


def ends(g,n):
    data=g['members'][n]
    a,b=(np.array(data[k],float) for k in ('start','end'))
    length=np.linalg.norm(b-a)
    radius=data['width']/2
    wall=WALL[g['sections'][n]]
    for i,(point,far) in enumerate(((a,b),(b,a))):
        post=POSTS[n][i]
        column=g['members'][post]
        u=(far-point)/length
        h=np.array([u[0],u[1],0.])
        c=np.linalg.norm(h)
        h/=c
        k=np.array([0.,0.,np.sign(u[2])])
        s=abs(u[2])
        w=np.cross(h,k)
        v=c*k-s*h
        # Distance from the beam/post work point to its column face. Clear
        # the slab, the floor edge, the capping members and the rolled flanges.
        assert np.allclose(column['start'][:2],point[:2])
        face=column['width']/2
        edge={0.:.5,106.5:1.5,112.5:8.,225.:1.,230.32:1.}[point[2]]
        half=radius+.625
        start=max((face+1.+half*s)/c,(edge+.5+half*c)/s,face*c+(edge+11)*s-LAP+.5)
        yield dict(post=post,point=point,u=u,h=h,v=v,w=w,k=k,face=face,half=half,
                   edge=edge,cut=start,plate=name_for(n,i),radius=radius,wall=wall)


def make(g,n):
    e0,e1=list(ends(g,n))
    o,u,v,w=(e0[key] for key in ('point','u','v','w'))
    r=e0['radius']
    t=e0['wall']
    first=e0['cut']
    last=np.linalg.norm(e1['point']-o)-e1['cut']
    assert last-first>2*(LAP+RELIEF)
    outer=prism(o,u,v,w,[(first,last),(-r,r),(-r,r)])
    inner=prism(o,u,v,w,[(first-1,last+1),(-r+t,r-t),(-r+t,r-t)])
    tube=outer-inner
    plates={}
    for e in (e0,e1):
        o,u,v,w=(e[key] for key in ('point','u','v','w'))
        face=o+e['face']*e['h']
        cut=e['cut']
        # The same basis locates the square tube end, two slots and tongue.
        # Build the post edge and the lap directly, with no arbitrary hull pads.
        points=[face+e['k']*z for z in (e['edge'],e['edge']+11)]
        points.extend(o+u*x+v*y for x in (cut,cut+LAP) for y in (-e['half'],e['half']))
        plates[e['plate']]=M.hull_points(np.array([p+w*j for p in points for j in (-GAUGE/2,GAUGE/2)]))
        tube-=prism(o,u,v,w,[(cut-1,cut+LAP+RELIEF),(-r-1,r+1),(-GAUGE/2,GAUGE/2)])
    if n=='BR-S-2':
        # Preserve the selected center crossing and its opposing cover plates.
        other=next(ends(g,'BR-S-1'))
        tube-=prism(np.array(g['joint_review']['shed']['point']),
                    other['u'],other['v'],other['w'],[(-35,35),(-1.5,1.5),(-3,3)])
    return {n:tube,**plates}


def check(g,solids):
    """Measure the actual quantized meshes, including open slot mouths and intact tips."""
    results={}
    for n in POSTS:
        tube=solids[n]
        assert len(tube.decompose())==(2 if n=='BR-S-2' else 1),n
        for e in ends(g,n):
            key=e['plate']
            plate=solids[key]
            o,u,v,w=(e[s] for s in ('point','u','v','w'))
            post=solids[e['post']]
            assert plate.min_gap(post,1)<.001 and plate.min_gap(tube,1)<.001,key
            assert (tube^plate).volume()<.001 and (post^plate).volume()<.001,key
            vs=plate.to_mesh64().vert_properties[:,:3]-o
            at_face=vs[np.abs(vs@e['h']-e['face'])<.001]
            assert len(at_face)==4 and abs(np.ptp(at_face@e['k'])-11)<.001,key
            for sign in [-1,1]:
                mid=sign*(e['radius']-.5*e['wall'])
                def sample(x0,x1,z):
                    return prism(o,u,v,w,[(e['cut']+x0,e['cut']+x1),
                                          (mid-.04,mid+.04),(z-.04,z+.04)])
                # Both walls have a continuous channel open to the tube end.
                # The tongue occupies it on both sides for the entire modeled lap.
                lap=sample(-.15,LAP-.01,0)
                assert (tube^lap).is_empty() and (plate^lap).volume()>.999*lap.volume(),key
                gap=sample(LAP+.02,LAP+RELIEF-.02,0)
                assert (tube^gap).is_empty() and (plate^gap).is_empty(),key
                for test in [sample(LAP+RELIEF+.02,LAP+RELIEF+.2,0),
                             sample(.02,LAP,-.24),sample(.02,LAP,.24)]:
                    assert (tube^test).volume()>.999*test.volume(),key
            results[key]=dict(tube=n,column=e['post'],axis_cut_from_workpoint_in=round(e['cut'],5),
                              concept='centered gusset entering two opposing open slots',
                              detail_status='fit only, welds and capacities unresolved')
    return results
