"""Full-frame trial CAD. Inches in model coordinates, native packed mesh on output."""
import itertools
from trial import *
from loft_fit import box,mf
from east_fit import packed
import accepted_frame as ac
from accepted_frame import unpack,read

TOP=238.25
ENDS={U:('BE.small@2.5','BE.small@268.0'),RW:('@-34,3,147.355','BE.small@2.5')}
Z0=161.9164427665153-s.d/2
SLOPE=.288675/265.5
GOLD='#bd8026'
BLUE='#407998'
BOLT='#334658'
def shape(k):return SHAPES[k]

def assembly(option='repeat'):
    page,view,mesh=read(BASE/'match19')
    g=json.loads((BASE/'match19'/'geometry.json').read_text())
    if W=='W12X22':
        import east_fit
        # Rebuild the two upper beams with identical top faces. Keep
        # this study's viewport assets and the original floor until recut.
        g,new_mesh,*_=east_fit.assembly(W,match=True)
        for name in (U,RW,*('LT.R%02d'%i for i in range(1,13))):
            mesh[name].update(new_mesh[name])
    review=g['joint_review']
    objects={k:unpack(v) for k,v in mesh.items() if v['category']!='crane'}
    old=objects.copy()
    frame={k for k,v in mesh.items() if v['category']=='frame'}
    changed=set()
    hardware=set()
    near=[]
    fit={}
    sockets={}
    def put(k,item,color=None):
        if item.volume()<=0:raise ValueError(k)
        if k not in mesh:
            frame.add(k)
            hardware.add(k)
        mesh.setdefault(k,{}).update(packed(k,item,color or mesh.get(k,{}).get('color','#acbbc4')))
        obj=objects[k]=unpack(mesh[k])
        review['volumes_in3'][k]=round(obj.volume(),5)
        changed.add(k)
        assert obj.volume()>0 and abs(obj.volume()/item.volume()-1)<.007,(k,obj.volume(),item.volume())
    def delete(k):
        del mesh[k],objects[k]
        frame.remove(k)
        review['volumes_in3'].pop(k)
        review['contacts']=[q for q in review['contacts'] if k not in q]
    def split_node(mark,parent,child,xyz):
        g['nodes'][parent]['members'].remove(mark)
        g['nodes'][child]=dict(zip('xyz',xyz),support=False,members=[mark])
        g['segments']=[[m,child if m==mark and u==parent else u,child if m==mark and v==parent else v]
                       for m,u,v in g['segments']]
    if W=='W12X22':
        from loft_fit import beam
        import loft_fit
        # Retain tab holes and 118.5 in top. Use the prior two-piece
        # beam generator with the new flange and web in this scope only.
        with patch.dict(loft_fit.SHAPES,{'W12X19':s}):
            center=beam(put,review)
        g['sections']['B-2']=W
        g['members']['B-2'].update(depth=s.d,width=s.b,web_in=s.tw,flange_in=s.t,
               solid_axis_z_in=center,bottom_in=118.5-s.d)
        for name in review['seat_updates']:
            x1,y1,_,x2,y2,_=old[name].bounding_box()
            d=1 if y2>185 else -1
            outside=y2 if d==1 else y1
            inside=185+d*s.tw/2
            seat=box((x1+x2)/2,(outside+inside)/2,111.125,x2-x1,abs(outside-inside),.25)
            seat+=box((x1+x2)/2,inside+d*.125,110,x2-x1,.25,2.5)
            put(name,seat)
            for joist in review['seats'][name]:
                assert objects[name].min_gap(objects[joist],1)<.001
    # Change only the W8 perimeter. Reduce the four W8 profiles in their
    # own miter coordinates. Roof top remains fixed, rails keep their levels.
    a=TRIALS[option]
    dims=shape(a.rim)
    drop=dims.d-7.93
    for n in (('Cross W girder','Cross E girder') if drop else ()):
        for parent in [k for k,v in g['nodes'].items() if n in v['members'] and k.startswith('Fascia')]:
            node=g['nodes'][parent]
            child=parent+' rail'
            split_node(n,parent,child,[node[p] for p in 'xyz'])
            for q in g['links']:
                if q[0]==parent and q[1].startswith('Cap node '):q[0]=child
    for n,d in g['nodes'].items():
        if set(d['members'])&set(RIM):d['z']-=drop/2
        if n.endswith(' underside') and n.startswith('Fascia at '):
            d['z']-=drop
            for k in d['members']:
                v=g['members'][k]
                for p in ('start','end'):
                    if abs(v[p][2]-230.32)<.01:v[p][2]=TOP-dims.d
                put(k,old[k]-box(*v['end'][:2],TOP-dims.d+4,700,700,8))
    for mark in RIM:
        v=g['members'][mark]
        for p in ('start','end'):v[p][2]-=drop/2
        v.update(depth=dims.d,width=dims.b,flange_in=dims.t,web_in=dims.tw)
        g['sections'][mark]=a.rim
        def morph(pt):
            x,y,z=pt
            xy=[]
            for p,ref in [(x,[-34.,211.5]),(y,[71.,268.])]:
                q=min(ref,key=lambda w:abs(p-w))
                delta=p-q
                assert abs(abs(delta)-3.25)<.001 or abs(abs(delta)-.1225)<.001
                xy.append(q+np.sign(delta)*(.5*dims.b if abs(delta)>1 else .5*dims.tw))
            i=np.argmin(abs(np.array([230.32,230.72,237.85,238.25])-z))
            return (*xy,[TOP-dims.d,TOP-dims.d+dims.t,TOP-dims.t,TOP][i])
        put(mark,old[mark].warp(morph))
    for item in g['steel']:
        k=item[0]
        if k in RIM:
            v=g['members'][k]
            item[1:]=[v['start'],v['end'],'W',dims.b,dims.d,dims.t,dims.tw]
    g['fascia_bearing_in']=TOP-dims.d
    # The deeper W8x18 lower flange leaves the existing runway below-cope
    # clear. Preserve 1/16 in coordination gap at the ends of the rail webs.
    for name in ('Cross W girder','Cross E girder'):
        x=g['members'][name]['start'][0]
        for y,sign in [(71,1),(268,-1)]:
            # The previous cope stops further from the web and is retained.
            gap=objects[name].min_gap(objects['CT.top' if y==71 else 'R-W4'],1)
            fit[name+str(y)]=gap
    # Show nominal wall thickness in all 15 square posts. Preserve the
    # original outer faces, clips and interruptions. Corner radii schematic.
    for k in POSTS:
        q=a.overrides().get(k,HEAVY)
        tnom=.1875 if q==THIN else .25
        v=g['members'][k]
        v['nominal_wall_in']=tnom
        g['sections'][k]=q
        x,y=v['start'][:2]
        put(k,objects[k]-box(x,y,130,5-2*tnom,5-2*tnom,400))
    for mark,y in zip(POST,(71.,185.)):
        delete(mark+' bearing envelope')
        v=g['members'][mark]
        z=v['tube_bottom_in']
        parent='BE.small@'+str(y)
        child=mark+'.seat'
        v['start'][2]=z
        split_node(mark,parent,child,v['start'])
        del g['releases'][mark+'#0']
        # Top level, underside cut to the girder slope.
        def slope(obj):
            return obj.transform([[1,0,0,0],[0,1,0,0],[0,SLOPE,1,-y*SLOPE]])
        seat=box(211.5,y,z-.5,5.5,5.75,1)-slope(box(211.5,y,z-1.5+.0004,7,7,2))
        put(mark+' seat',seat,GOLD)
        near.extend([[U,mark+' seat'],[mark+' seat',mark]])
        # Two pairs of transverse stiffeners. Clip inside corners clear
        # of the W-shape fillet. Blanks stop inside the outer flange edge.
        ribs=mf.Manifold()
        for sign,side in itertools.product((-1,1),repeat=2):
            cx=211.5+side*(s.tw/2+.875)
            cy=y+2.35*sign
            cz=z-.5-s.d/2
            rib=box(cx,cy,cz,1.75,.25,s.d-2*s.t-.002)
            for dz in [-1,1]:
                rib-=box(211.5,cy,cz+dz*(s.d/2-s.t),1.4,1,1.25)
            ribs+=slope(rib)
        put(mark+' ribs',ribs,BLUE)
        near.append([U,mark+' ribs'])
    for mark in (U,RW):
        v=g['members'][mark]
        beam=old[mark]
        for q in list(g['releases']):
            if q.startswith(mark+'#'):del g['releases'][q]
        for j,parent in enumerate(ENDS[mark]):
            point=g['nodes'][parent]
            sign=1-2*j
            start=np.array([point[k] for k in 'xyz'])
            along=np.array([0,sign,0] if mark==U else [sign,0,0])
            side=np.array([1,0,0] if mark==U else [0,-1,0])
            up=np.array([0,0,1])
            bearing=start+OFF*along
            if mark==U:bearing+=up*sign*OFF*SLOPE
            joint=mark+'.tab.'+'ij'[j]
            split_node(mark,parent,joint,bearing.tolist())
            v[['start','end'][j]]=bearing.tolist()
            anchor='S3' if parent==ENDS[U][0] else ('W1' if mark==RW else 'N2')
            prefix=mark+' at '+anchor
            def place(obj):
                return obj.transform(np.stack((along,side,up,bearing-TAB*along),axis=1).tolist())
            def cyl(x,y,z,r,L,n=40):
                return mf.Manifold.cylinder(L,r,r,n,center=True).rotate((-90,0,0)).translate([x,y,z])
            pad=box(.25,0,0,.5,WIDTH,HEIGHT)
            tab=box(2.75,s.tw/2+.375/2,0,4.5,.375,9.)
            beam-=place(box(-1,0,0,4,10,18))
            bolt=mf.Manifold()
            for h in (-3.,0.,3.):
                hole=cyl(3,0,h,13/32,4)
                tab-=hole
                beam-=place(hole)
                # Simplified hex head, washers, nut, shank and exposed end.
                bolt+=cyl(3,.2,h,.375,2.5)
                for sy in [-1,1]:
                    face=sy*s.tw/2+(.375 if sy==1 else 0.)
                    bolt+=cyl(3,face+sy*.0625,h,.75,.125)
                    thick=.625 if sy==1 else .5
                    bolt+=cyl(3,face+sy*(.125+thick/2),h,.705,thick,6)
                    sockets[(prefix,sy,h)]=place(cyl(3,face+sy*3.02,h,1.0625,6.))
            for suffix,part,col in [(' pad',pad,BLUE),(' tab',tab,GOLD),(' fasteners',bolt,BOLT)]:
                put(prefix+suffix,place(part),col)
            near.extend([[anchor,prefix+' pad'],[prefix+' pad',prefix+' tab'],
                         [prefix+' tab',mark],[prefix+' fasteners',mark],[prefix+' fasteners',prefix+' tab']])
        put(mark,beam)
    # A repeated high-end closure under the outside W flange. The
    # underside of the flange and vertical web carry the stand-off.
    for i in range(1,13):
        mark='LT.R%02d'%i
        y=g['nodes']['LT.beam.%d.high'%i]['y']
        high=Z0+s.d/2+s.t*(-1)+(y-2.5)*SLOPE-.0005
        face=211.5+s.b/2
        def pitch(obj):
            return obj.transform([[1,0,0,0],[0,1,0,0],[0,SLOPE,1,-y*SLOPE]])
        plate=box(face-.125,y,high-1.5,.25,2.875,3.)
        # Cope the back rib near the root radius of the flange.
        length=(s.b-s.tw)/2-.25
        rib=box(face-.25-length/2,y,high-1.5,length,.25,3.)
        rib-=box(211.5,y,high,1.375,1.,1.25)
        name=mark+' high clip'
        put(name,pitch(plate+rib),BLUE)
        near.extend([[U,name],[mark,name]])
    # End tabs inside the existing double copes at the two runway
    # beams. The trial hardware locates the interface only.
    for mark in ('Cross W girder','Cross E girder'):
        part=old[mark]
        x=g['members'][mark]['start'][0]
        for y,sign,support in [(71.,1,'CT.top'),(268.,-1,'R-W4')]:
            def work(obj):
                return obj.transform([[0,1,0,x],[sign,0,0,y],[0,0,1,234.285]])
            prefix=mark+' at '+support
            part-=work(box(-.375,0,0,2,2,8))
            tweb=.245/2
            start=dims.tw/2
            # Keep the bolt line outside both glazing and wall envelopes.
            reach=5.5
            tab=box(start+reach/2,tweb+.3125/2,0,reach,.3125,5.75)
            bolts=mf.Manifold()
            for h in (-1.375,1.375):
                hole=cyl(4.,0,h,13/32,4)
                tab-=hole
                part-=work(hole)
                bolts+=cyl(4.,.2,h,.375,2.5)
                for sy in (-1,1):
                    face=sy*tweb+(.3125 if sy==1 else 0.)
                    bolts+=cyl(4.,face+sy*.0625,h,.75,.125)
                    bolts+=cyl(4.,face+sy*.425,h,.705,.6,6)
                    sockets[(prefix,sy,h)]=work(cyl(4.,face+sy*3.02,h,1.0625,6.))
            put(prefix+' tab',work(tab),GOLD)
            put(prefix+' fasteners',work(bolts),BOLT)
            near.extend([[support,prefix+' tab'],[prefix+' tab',mark],
                         [prefix+' fasteners',mark],[prefix+' fasteners',prefix+' tab']])
        put(mark,part)
    review['contacts']=[q for q in review['contacts'] if not
                        (q[0] in (U,RW) and q[1] in ('S3','N2','W1'))]
    return g,objects,mesh,view,page,old,frame,hardware,changed,near,fit,sockets

if __name__=='__main__':
    g,objects,mesh,view,page,old,frame,hardware,changed,near,fit,sockets=assembly()
    print(len(frame),len(changed),len(hardware),fit)
    for i,j in near+g['joint_review']['contacts']:
        gap=objects[i].min_gap(objects[j],2)
        if gap>.001:print('gap',i,j,gap)
    for i,j in itertools.combinations(sorted(frame),2):
        if i in changed or j in changed:
            vol=(objects[i]^objects[j]).volume()
            if vol>.001:print('hit',i,j,round(vol,4),round((old[i]^old[j]).volume(),4) if i in old and j in old else 0.)
