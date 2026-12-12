"""Check a flush-top B-2 and guided post feet in the full selected assembly."""
from loft import ACCEPTED, HERE, PIN, TRAVEL, SHAPES, FEET, json, np
from accepted_frame import read, unpack, cad, trimesh, mf
from itertools import combinations

def box(x,y,z,a,b,c):
    return mf.Manifold.cube((a,b,c),center=True).translate((x,y,z))

def pin(x,y,z,r,h,sides=48):
    return mf.Manifold.cylinder(h,r,r,sides,center=True).rotate((-90,0,0)).translate((x,y,z))

def beam(put,review):
    # Two cut lengths. Preserve the centerlines of every tab bolt and
    # the accepted floor underside. Keep the BWI cap and ribs untouched.
    s=SHAPES['W12X19']
    low,high=-31.12,247.005
    z=118.5-s.d/2
    web=s.tw/2
    length=high-low
    x0=(high+low)/2
    b=box(x0,185,z,length,s.tw,s.d-2*s.t)
    for sign in (-1,1):
        b+=box(x0,185,z+sign*(s.d-s.t)/2,length,s.b,s.t)
    b-=box(3.75,185,z,1.1,10,18)
    for sign in (-1,1):
        b-=box(3.75,185,112.5+sign*6.25,4.6,10,2)
        for side in (-1,1):
            b-=pin(3.75+side*2.3,185,112.5+sign*5.5,.25,8)
    for joint in review['joints']:
        if joint['end']!='B-2':continue
        a,_,_=joint['axis_in']
        d=joint['side']
        g={'BWI':.11,'BE':.115,'W3':0}[joint['through']]
        tab=box(a+d*(g+3.75)/2,185+web+.15625,112.5,3.75-g,.3125,8.75)
        bolts=mf.Manifold()
        for dz in (-2.875,0,2.875):
            x=a+d*2.25
            h=112.5+dz
            hole=pin(x,185,h,.35,4)
            tab-=hole
            b-=hole
            bolts+=pin(x,185+.15625,h,.3125,1.4)
            for y in (185-web-.195,185+web+.3125+.195):
                bolts+=pin(x,y,h,.564,.39,6)
        put(joint['tab'],tab)
        put(joint['bolt_set'],bolts)
    put('B-2',b)
    return z

def straight_shoe(x,y):
    # Clearance model only. Fixed tongue, moving clevis and captive pin.
    # The longitudinal section of the opening is tangent at both end stops.
    plate=box(x,y,118.75,5,3.9,.5)
    tongue=box(x,y,121.25,3.75,.5,4.5)
    slot=mf.Manifold.batch_hull([pin(x,y,z,.53125,2) for z in (PIN+.03125,PIN+TRAVEL-.03125)])
    fixed=plate+(tongue-slot)
    fork=box(x,y,124.25,5,5,.5)
    for sign in (-1,1):
        fork+=box(x,y+sign*.5625,122.,3.25,.5,4)
    fork-=pin(x,y,PIN,.5,4)
    axle=pin(x,y,PIN,.5,1.75)
    for sign in (-1,1):
        axle+=pin(x,y+sign*1.,PIN,.75,.375)
    return fixed,fork,axle

def shoe(x,y):
    # Conceptual captured carriage and spherical eye. A square shoe slides
    # in the fixed blade. Side lips capture both faces. A removable pin
    # through a spherical inner race lets the fork turn relative to the shoe.
    plate=box(x,y,118.75,5,3.9,.5)
    blade=box(x,y,121.4375,3.75,1,4.875)
    window=box(x,y,PIN+TRAVEL/2,2,3,2+TRAVEL)
    fixed=plate+(blade-window)
    fork=box(x,y,124.5,5,5,.5)
    block=box(x,y,PIN,2,1,2)
    axle=pin(x,y,PIN,.375,3.25)
    for d in (-1,1):
        fork+=box(x,y+d*1.25,122.125,3.25,.5,4.25)
        block+=box(x,y+d*.625,PIN,2.5,.25,2)
        axle+=pin(x,y+d*1.6875,PIN,.625,.375)
    fork-=pin(x,y,PIN,.375,4)
    # The 0.004 in radial display clearance allows for mesh faceting.
    sphere=lambda r:mf.Manifold.sphere(r,64).translate((x,y,PIN))
    block-=sphere(.754)+pin(x,y,PIN,.475,3)
    race=sphere(.75)-pin(x,y,PIN,.375,3)
    return fixed,fork,axle,block,race

def build():
    g=json.loads((ACCEPTED/'geometry.json').read_text())
    page,view,mesh=read(ACCEPTED)
    review=g['joint_review']
    old_names=set(g['members'])|set(review['volumes_in3'])
    old={k:unpack(mesh[k]) for k in old_names}
    changed=set()
    def put(name,obj,color='#c8cdd0'):
        tri=obj.to_mesh64()
        model=trimesh.Trimesh(tri.vert_properties[:,:3]*25.4,tri.tri_verts,process=False)
        entry=mesh.setdefault(name,{})
        entry.update(cad.pack_mesh(cad.Part(name,'frame','study',entry.get('color',color)),model))
        review['volumes_in3'][name]=round(unpack(entry).volume(),5)
        changed.add(name)
    center=beam(put,review)
    s=SHAPES['W12X19']
    g['sections']['B-2']=s.name
    g['members']['B-2'].update(depth=s.d,width=s.b,web_in=s.tw,flange_in=s.t,solid_axis_z_in=center,
            top_in=118.5,bottom_in=106.3,analysis_axis_z_in=112.5)
    # Preserve each seat's outboard edge. Move its vertical leg against
    # the wider web. No joist or flooring geometry is moved.
    seats=[]
    for n,(joist,support) in review['seats'].items():
        if support!='B-2':continue
        x1,y1,_,x2,y2,_=old[n].bounding_box()
        d=1 if y2>185 else -1
        outside=y2 if d==1 else y1
        inside=185+d*s.tw/2
        seat=box((x1+x2)/2,(outside+inside)/2,111.125,x2-x1,abs(outside-inside),.25)
        seat+=box((x1+x2)/2,inside+d*.125,110,x2-x1,.25,2.5)
        put(n,seat)
        seats.append(n)
    assert len(seats)==29
    guides={}
    for post,point in FEET.items():
        x,y=211.5,g['nodes'][point]['y']
        target='B-2' if post=='E.W3' else 'B-1'
        g['nodes'][point]['members'].remove(post)
        node=post+'.pin'
        g['nodes'][node]=dict(x=x,y=y,z=PIN,support=False,members=[post])
        seg,=[seg for seg in g['segments'] if seg[0]==post and seg[1]==point]
        seg[1]=node
        g['members'][post]['start'][2]=PIN
        g['members'][post]['tube_bottom_in']=124.75
        h=old[post].bounding_box()[-1]-124.75
        tube=box(x,y,124.75+h/2,5,5,h)-box(x,y,124.75+h/2,4.5,4.5,h+2)
        put(post,tube)
        tags=[post+' '+part for part in ('slide base','fork','pin','carriage','spherical race')]
        for tag,obj,color in zip(tags,shoe(x,y),('#30878e','#acc0c5','#b55c28','#dc9b32','#49657b')):
            put(tag,obj,color)
        base,fork,axle,block,race=tags
        review['contacts'].remove([post,target])
        review['contacts'].extend([[post,fork],[fork,axle],[axle,race],[base,block],[base,target]])
        guides[post]=dict(base_node=point,post_node=node,parts=tags,beam=target,
            travel_in=TRAVEL,rotation='free at pin in analysis',axis='vertical',status='Trial geometry only')
    g['guides']=guides
    g['source_selection']=g.pop('selection')
    g.update(frame_version=HERE.name,status='Independent loft trial. Review only.',
             graph_basis='Inherited beam work lines. Separate pin nodes and guide offsets in guides.')
    review['source_analysis']=HERE.name
    review['seat_updates']=seats
    objs={k:unpack(mesh[k]) for k in old_names|changed}
    gaps=[(i,j,objs[i].min_gap(objs[j],2)) for i,j in review['contacts'] if objs[i].min_gap(objs[j],1)>.001]
    assert not gaps,gaps
    assert len(objs['B-2'].decompose())==2
    assert np.allclose(objs['B-2'].bounding_box(),[-31.12,182.995,106.3,247.005,187.005,118.5],atol=.0003)
    for n in seats:
        for j in review['seats'][n]: assert objs[n].min_gap(objs[j],1)<.001
    conflicts=[]
    for i,j in combinations(sorted(objs),2):
        v=(objs[i]^objs[j]).volume()
        if v>.001:conflicts.append([i,j,round(v,4)])
    additions=[pair for pair in conflicts if pair not in review['other_intersections_in3']]
    assert not additions,additions[:15]
    assert conflicts==review['other_intersections_in3']
    print(len(changed),'changed solids,',len(review['contacts']),'contacts,',len(conflicts),'retained roof conflicts')
    review['guide_fit']=audit(g,mesh,changed,objs,old)
    return g,mesh,view,page,changed,objs,old


def audit(g,mesh,changed,objs,old):
    report={}
    for post,v in g['guides'].items():
        base,fork,axle,block,race=[objs[k] for k in v['parts']]
        assert (fork^axle).volume()<.001
        for lift in np.linspace(0,TRAVEL,41):
            for obj in (fork,axle,block):
                assert (base^obj.translate((0,0,lift))).volume()<.001
        for lift in (0,TRAVEL):
            assert base.min_gap(block.translate((0,0,lift)),1)<.001
        for lift in (-.05,TRAVEL+.05):
            assert (base^block.translate((0,0,lift))).volume()>.01
        assert .001<block.min_gap(race,1)<.01
        envelope=old[post]
        for tag in v['parts']:
            assert (objs[tag]-envelope).volume()<.001
        report[post]=dict(hardware_lb=round(.283*sum(objs[k].volume() for k in v['parts']),3),
                          travel_samples=41,verified_end_contacts=2)
    report['context']=[]
    for k,d in mesh.items():
        if d['category'] in {'frame','crane'}:continue
        obj=unpack(d)
        for x in sorted(changed):
            vol=(obj^objs[x]).volume()
            if vol>.001:
                assert d['category']!='floors',(k,x,vol)
                prior=(obj^old[x]).volume() if x in old else 0.
                report['context'].append([k,x,round(prior,4),round(vol,4)])
                if k!='Walls' and x in old:assert vol<=prior+.001,(k,x,prior,vol)
    return report

if __name__=='__main__':
    build()
