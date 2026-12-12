"""Packed-solid fit and clearance checks on the S3 to N2 line."""
from transfer import *
from loft_fit import box
from accepted_frame import read,unpack,cad,trimesh
from itertools import combinations

def packed(name,obj,color='#c8cdd0'):
    m=obj.to_mesh64()
    tri=trimesh.Trimesh(m.vert_properties[:,:3]*25.4,m.tri_verts,process=False)
    return cad.pack_mesh(cad.Part(name,'frame','trial',color),tri)

def shape(s,z,slope=0):
    # Horizontal section stations. Preserve actual pitch of the existing top edge.
    x,y=211.5,135.25
    item=box(x,y,z-s.d/2,s.tw,260.5,s.d-2*s.t)
    for depth in (s.t/2,s.d-s.t/2):
        item+=box(x,y,z-depth,s.b,260.5,s.t)
    return item.transform([[1,0,0,0],[0,1,0,0],[0,slope,1,-2.5*slope]])

def surfaces(g,size):
    s=SHAPES[size]
    z=g['members'][U]['start'][2]+g['members'][U]['depth']/2
    slope=(g['members'][U]['end'][2]-g['members'][U]['start'][2])/265.5
    part=unpack(packed(U,shape(s,z,slope)))
    return s,z,slope,part

def tube(s,z,slope):
    x,y=211.5,135.25
    wall=.25
    body=box(x,y,z-s.d/2,3,260.5,s.d)-box(x,y,z-s.d/2,3-2*wall,265,s.d-2*wall)
    return body.transform([[1,0,0,0],[0,1,0,0],[0,slope,1,-2.5*slope]])

def assembly(size,omit=False,match=False):
    g=json.loads((ACCEPTED/'geometry.json').read_text())
    page,view,mesh=read(ACCEPTED)
    rv=g['joint_review']
    objs={n:unpack(d) for n,d in mesh.items() if d['category']!='crane'}
    source=objs.copy()
    changes=set()
    def put(n,item,color='#afc1c8'):
        d=mesh.setdefault(n,{})
        d.update(packed(n,item,d.get('color',color)))
        changes.add(n)
        objs[n]=unpack(d)
        rv['volumes_in3'][n]=round(objs[n].volume(),5)
    from loft_fit import build
    floor,parts,_,_,altered,_,_=build()
    for k in sorted(altered):
        if any(k.startswith(post) for post in P):continue
        mesh[k]=parts[k]
        changes.add(k)
        objs[k]=unpack(mesh[k])
        rv['volumes_in3'][k]=round(objs[k].volume(),5)
    rv['seat_updates']=floor['joint_review']['seat_updates']
    g['members']['B-2']=floor['members']['B-2']
    g['sections']['B-2']=W
    g['sections'][U]=size
    s=SHAPES[size]
    old=g['members'][U]
    y0=2.5
    slope=(old['end'][2]-old['start'][2])/265.5
    top=old['start'][2]+old['depth']/2
    shift=(old['depth']-s.d)/2
    def level(y):return top+(y-y0)*slope
    def pitched(x,y,z,w,d,h):
        return box(x,y,z,w,d,h).transform([[1,0,0,0],[0,1,0,0],[0,slope,1,-2.5*slope]])
    wide=s.family=='W'
    put(U,shape(s,top,slope) if wide else tube(s,top,slope))
    for end in ('start','end'):old[end][2]+=shift
    old.update(width=s.b,depth=s.d,family=s.family)
    if wide:old.update(web_in=s.tw,flange_in=s.t)
    else:old['nominal_wall_in']=.25
    for n,v in g['nodes'].items():
        if U in v['members']:v['z']+=shift
    if match:
        # Match the centerlines at the S3 corner. The top flange remains
        # at the original five bearing levels along R-W1.
        assert wide and not omit
        x=88.75
        z=top-s.d/2
        rw=box(x,2.5,z,240.5,s.tw,s.d-2*s.t)
        for sign in [-1,1]:
            rw+=box(x,2.5,z+sign*(s.d-s.t)/2,240.5,s.b,s.t)
        put(RW,rw)
        g['sections'][RW]=size
        g['members'][RW].update(width=s.b,depth=s.d,web_in=s.tw,flange_in=s.t)
        for end in ('start','end'):g['members'][RW][end][2]=z
        joint=END[0]
        before='@211.5,3,147.355'
        g['segments'].remove(['S3',before,joint])
        g['nodes'].pop(before)
        g['nodes'][joint]['members'].append(RW)
        g['segments']=[[joint if q==before else q for q in seg] for seg in g['segments']]
        for v in g['nodes'].values():
            if RW in v['members']:v['z']=z
        assert before not in str(g['links'])
    for k in list(g['releases']):
        if k.startswith(U+'#'):del g['releases'][k]
    no=[False]*6
    pin=[False]*4+[True,True]
    g['releases'][U+'#0']=[pin,no]
    g['releases'][U+'#14']=[no,pin]
    for post,(lo,mid) in P.items():
        y=g['nodes'][mid]['y']
        v=g['members'][post]
        obsolete='BE.upper@'+str(int(y))
        assert g['nodes'][obsolete]['members']==[post]
        g['nodes'].pop(obsolete)
        g['nodes'][lo]['members'].remove(post)
        g['segments']=[q for q in g['segments'] if obsolete not in q]
        if omit and post=='E.W3':
            g['fascia_supports'].remove(post)
            for node in [mid,'Fascia at 211.5,185 underside']:
                g['nodes'][node]['members'].remove(post)
            g['segments']=[q for q in g['segments'] if q[0]!=post]
            for d in (mesh,objs,g['sections'],g['members'],rv['volumes_in3']):d.pop(post,None)
            rv['contacts']=[q for q in rv['contacts'] if post not in q]
            continue
        g['releases'][post+'#0']=[pin,no]
        v['start'][2]=level(y)-s.d/2
        # A seat volume for coordination only. Its top is level and its
        # underside follows the slight slope. Preserve the post footprint.
        bottom=level(y)+.5
        v['tube_bottom_in']=bottom
        hi=source[post].bounding_box()[-1]
        put(post,box(211.5,y,(hi+bottom)/2,5,5,hi-bottom)-box(211.5,y,(hi+bottom)/2,4.5,4.5,hi-bottom+2))
        seat=post+' bearing envelope'
        # Allow one mesh rounding interval at a wide-flange seat.
        allowance=.0004 if wide else 0.
        plate=box(211.5,y,bottom-.5,5,5,1)-pitched(211.5,y,top-1+allowance,6,6,2)
        put(seat,plate,'#cc9144')
        rv['contacts'].remove([post,'B-2' if post=='E.W3' else 'B-1'])
        rv['contacts'].remove([U,post])
        rv['contacts'].extend([[U,seat],[seat,post]])
    # Existing lean-to cut faces end at x=213.47. Show the offset explicitly.
    # No fictitious extension of the roof surface or its twelve tributary areas.
    for i in range(1,13):
        n='LT.R%02d'%i
        low=objs[n].bounding_box()[0]
        y=g['nodes'][f'LT.beam.{i}.high']['y']
        if wide:
            # Keep rafter work points. Trim only the cut end to the new flange face.
            face=211.5+s.b/2
            put(n,objs[n]-box(face-5,y,level(y),10,6,16))
            g['members'][n]['cut_face_x_in']=face
            rv['contacts'].append([U,n])
            continue
        name=n+' interface envelope'
        put(name,box((213+low)/2,y,level(y)-1.65,low-213,2,2.3),'#cc9144')
        rv['contacts'].extend([[U,name],[name,n]])
    report={}
    frame=set(rv['volumes_in3'])|set(g['members'])
    for a,b in rv['contacts']:
        assert objs[a].min_gap(objs[b],2)<.001,(a,b)
    for n in rv['seat_updates']:
        for k in rv['seats'][n]:assert objs[n].min_gap(objs[k],1)<.001
    hits=[]
    for i,j in combinations(sorted(frame),2):
        if i not in changes and j not in changes:continue
        vol=(objs[i]^objs[j]).volume()
        if vol>.001:hits.append([i,j,round(vol,5)])
    assert not hits,hits[:12]
    context=[]
    for i in sorted(set(objs)-frame):
        for j in sorted(changes):
            v=(objs[i]^objs[j]).volume()
            if v>.001:context.append([i,j,round(v,4)])
    for p,(lo,mid) in P.items():
        assert not any(p in seg and lo in seg for seg in g['segments'])
    report['context_in3']=context
    if wide:report['rafter_end_allowance_in']=round((s.b-3.94)/2,4)
    if match:
        report['shoe_gaps_in']={i:objs[i].min_gap(objs[RW],2) for i,j in rv['contacts'] if j==RW and 'shoe' in i}
        assert len(report['shoe_gaps_in'])==5
    report['changed_parts']=len(changes)
    report['contacts']=len(rv['contacts'])
    report['frame_hits_in3']=hits
    report['basis']='Study contact only. Unresolved seat, rafter clips, local steel, weld and wall details.'
    rv['east_transfer']=report
    rv['source_analysis']=HERE.name
    g['source_selection']=g.pop('selection')
    g.update(status='Study only. No guides or hangers.',frame_version=HERE.name,
             graph_basis='Post workpoints at girder axis. See nominal top contact and offset envelopes.')
    g.pop('springs',None)
    g['spring_basis']='Spring forces excluded from trial CAD. See structural study.'
    print('CAD',size,len(changes),'changed, context',str(context)[:620])
    return g,mesh,view,page,report


def outer_fit(objs,size):
    # Direct substitutions only. Record interferences and gaps rather
    # than assuming that existing plates or bearing elevations will work.
    s=SHAPES[size]
    x,y,z=247.5,102.5,112.5
    m=box(x,y,z,s.tw,331,s.d-2*s.t)
    for sign in (-1,1):
        m+=box(x,y,z+sign*(s.d-s.t)/2,s.b,331,s.t)
    conflicts={}
    gaps={}
    for name,obj in objs.items():
        if name=='BE':continue
        volume=(m^obj).volume()
        if volume>.001:conflicts[name]=round(volume,4)
        if objs['BE'].min_gap(obj,1)<.001 and (gap:=m.min_gap(obj,2))>.001:
            gaps[name]=round(gap,4)
    return dict(overlap_in3=conflicts,lost_contacts_in=gaps)

def compare_fit():
    g=json.loads((ACCEPTED/'geometry.json').read_text())
    _,_,mesh=read(ACCEPTED)
    objs={n:unpack(d) for n,d in mesh.items() if d['category']!='crane'}
    roof='Hipped cap and lean-to'
    storage=['crate B1','shelving S1','shelving S2']
    result={}
    for size in sorted({t.size for t in TESTS.values()}-{'W6X8.5'}):
        s=SHAPES[size]
        if s.family=='W':
            _,_,_,part=surfaces(g,size)
        else:
            u=g['members'][U]
            part=tube(s,u['start'][2]+u['depth']/2,(u['end'][2]-u['start'][2])/265.5)
        def vol(name):return round((part^objs[name]).volume(),4)
        result[size]=dict(gap_per_side=round((3.94-s.b)/2,4),roof=vol(roof),
                          storage=sum(vol(k) for k in storage),rafter=sum(vol('LT.R%02d'%i) for i in range(1,13)))
    _,trial,_,_,_=assembly(W,match=True)
    parts={k:unpack(v) for k,v in trial.items() if v['category']=='frame'}
    result['outer']={size:outer_fit(parts,size) for size in (NARROW,W)}
    lower=shape(SHAPES[W],118.5)
    result[L]=[n for n,item in objs.items() if (lower^item).volume()>.001]
    # Square envelopes between the prescribed points. Trim the tips in
    # this obstruction test so the post joints aren't counted as clashes.
    for i,(a,b) in enumerate([(71,185),(185,268)]):
        z=g['nodes'][f'BE.small@{a}.0']['z']-(SHAPES[W].d-5.83)/2
        h=230.32-z;span=np.hypot(b-a,h)
        solid=box(0,0,0,3,span-14,3).rotate([np.degrees(np.arctan2(h,b-a)),0,0])
        solid=solid.translate([211.5,(a+b)/2,(230.32+z)/2])
        result['web'+str(i+1)]={k:round((solid^v).volume(),3) for k,v in objs.items() if (solid^v).volume()>.001}
    return result
