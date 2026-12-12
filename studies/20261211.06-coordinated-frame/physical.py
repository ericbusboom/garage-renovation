"""Fit study at fixed layout work points. Dimensions in inches, packed in hundredths of mm."""
from pathlib import Path
import sys
from unittest.mock import patch
from itertools import combinations
import csv
import lateral
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1]/'viz'/HERE.name
sys.path.insert(0,str(HERE.parent/'20261211.05-frame-review'))
import detail as prior
from detail import box,pin,M,WEB,solid,ROOT,SOURCE,cad,np,json,trimesh
from release import graph

GOLD = '#efbb45'
Z = 112.5
NEW = lateral.EAST_DIAGONAL
NORTH = 'BR-N-1'


def build():
    with patch.object(prior,'XJOIST',{}):
        page,data,quantum,view,meshes,g=prior.build()
    review=g['joint_review']
    changes=review['volumes_in3']
    original=json.loads(data.group(3))
    members=g['members']
    objs={k:solid(meshes[k]) for k in set(members)|set(changes)}
    contacts=[]
    def put(name,obj,group=None,color=None):
        m=obj.to_mesh64()
        mm=trimesh.Trimesh(m.vert_properties[:,:3]*25.4,m.tri_verts,process=False)
        old=meshes.get(name,{})
        part=cad.Part(name,group or old['category'],'study',color or old['color'])
        meshes[name]=cad.pack_mesh(part,mm)
        if 'member' in old:
            meshes[name]['member']=old['member']
        objs[name]=solid(meshes[name])
        changes[name]=round(objs[name].volume(),4)
        assert changes[name]>0,name

    def plate(name,obj,*bears,group='tabs'):
        put(name,obj,group,GOLD)
        contacts.extend((name,k) for k in bears)

    def shorten(name,axis,low,high):
        center=[0.,0.,0.]
        dims=[900.,900.,900.]
        center[axis]=(low+high)/2
        dims[axis]=high-low
        put(name,objs[name]^box(*center,*dims))

    # Supported loft ends. Cope only where equal-depth flanges interfere.
    def tab(tag,m,main,x,y,d=1,angle=0,cope=False,web=WEB):
        def at(obj):
            return obj.rotate((0,0,angle)).translate((x,y,Z))
        toe=web+.38
        tab=box(d*(web+3.75)/2,WEB+.15625,0,3.75-web,.3125,8.75)
        beam=objs[m]-at(box(d*(toe-4),0,0,8,8,15))
        if cope:
            for h in [-1,1]:
                beam-=at(box(0,0,h*6.25,4.6,8,2)+pin(d*2.3,0,h*5.5,.25,8))
        bolts=M()
        for z in (-2.875,0,2.875):
            a=d*2.25
            h=pin(a,0,z,.35,4)
            tab-=h
            beam-=at(h)
            bolts+=pin(a,.19,z,.3125,1.42)
            for b in (-WEB-.195,WEB+.3125+.195):
                bolts+=pin(a,b,z,.564,.39,6)
        put(m,beam)
        plate(tag+' plate',at(tab),m,main)
        put(tag+' bolts',at(bolts),'fasteners','#454d63')
        review['joints'].append(dict(station=tag,through=main,end=m,side=d,axis_in=[x,y,Z],
            tab=tag+' plate',bolt_set=tag+' bolts',bending='released',twist='retained in FEM'))
    for m,y in [('B-1',71),('B-1A',128),('B-2',185)]:
        tab(m+' east',m,'BE',247.5,y,-1,web=.115)
    tab('B-1A west','B-1A','BW',-34,128,cope=True)
    tab('B-2 west','B-2','W3',-31.5,185,web=0)
    for m,y,d in [('B-SO',-63,1),('B-S',2.5,-1)]:
        tab(m+' shed','Shed west beam',m,154,y,d,90)

    # Post cap transfers bearing and provides a positive roll-restraint interface.
    for d in (-1,1):
        for i in (-1,1):
            plate('J097 rib %s %s'%(d,i),
                box(3.75+d*(WEB+1.85)/2,185+i*1.75,Z,1.85-WEB,.25,11.47),'BWI')
    g['west_post'].update(head='Bearing cap with four web stiffeners. Positive restraint assumed. Base rotations free.')
    # Keep the doubled last shelf joist, trim the north joist end at the column face.
    for m in ('shelf SH joist 15','loft bay 3 joist 5'):
        s=members[m]
        x,a,z=s['start']
        b=s['end'][1]
        doubled=m.startswith('shelf')
        if not doubled:
            b=265.15
            s['end'][1]=b
        width=3. if doubled else 1.5
        s['width']=width
        put(m,box(x,(a+b)/2,z,width,b-a,7.25))
        for direction in ['north','south'] if doubled else ['north']:
            n=m+' '+direction+' seat'
            sign=1 if direction=='south' else -1
            if doubled:
                front=(2.5 if sign>0 else 71)+sign*WEB
                size,length,cx=4.,4.25-WEB,x
            else:
                front,size,length,cx=265.5,3.,2.5,42.25
                review['seats'][n]=[m,'N1']
            put(n,box(cx,front+sign*length/2,111.125,size,length,.25)+
                box(cx,front+sign*.125,110,size,.25,2.5))
    # Use one continuous east member. The spliced sensitivity is archived separately.
    put('BE',objs['BE'],'east-beam','#336c9c')
    review['east_beam']='One continuous W14 through E-S3, no field splice credited.'
    # Main perimeter girders frame into continuous columns. Model direct welded
    # interfaces at rigid nodes. Internal diaphragms / HSS wall checks pending.
    for m,x,y in [('W4',-34,268),('W3',-34,185),('N1',40.35,268),('N2',211.5,268),('SW0',-34,-63)]:
        for n in (['BW'] if x==-34 else [])+(['B-N'] if y==268 else ['B-SO'] if y==-63 else []):
            put(n,objs[n]-box(x,y,Z,5,5,15))
            contacts.append((m,n))
    # Rolled end beams frame into BE web. Full-depth transverse stiffeners at bearings.
    for m,y,n in [('E-S2',-63,'B-SO'),('E-S3',2.5,'B-S'),('E-N2',268,'B-N')]:
        shorten(m,2,0,105.15)
        plate(m+' bearing',box(247.5,y,105.4,5,5,.5),m,'BE')
        shorten(n,0,-50,247.385)
        contacts.append((n,'BE'))
        for d in [-1,1]:
            for i in [-1,1]:
                if (y==-63 and i==-1) or (y==268 and i==1): continue
                plate(m+' rib %s %s'%(d,i),box(247.5+d*(.115+2.4)/2,y+i*2.25,Z,
                      2.4-.115,.25,13.03),'BE')
    # Welded return where the equal-depth west and south beams meet.
    shorten('B-S',0,-32.005,248)
    plate('SW return',box((-32.005-34+WEB)/2,2.5,Z,1.995-WEB,.375,11.47),'B-S','BW')
    # Upper posts sit on beam tops. Local deck openings leave the perimeter fixed.
    floor=solid(meshes['Loft floor'])
    for n,x,y,beam in [('E.W3',211.5,185,'B-2'),('E.clerestory',211.5,71,'B-1'),
                        ('W2',-34,71,'BW'),('W1',-34,2.5,'BW'),('S3',211.5,2.5,'B-S'),
                        ('N-M',127.3625,268,'B-N')]:
        shorten(n,2,118.5,300)
        contacts.append((n,beam))
        floor-=box(x,y,119,5.25 if n!='N-M' else 3.25,5.25 if n!='N-M' else 3.25,4)
    for n in ('N1','N2','W4','W3'):
        x,y,_=members[n]['start']
        floor-=box(x,y,119,5.25,5.25,4)
    put('Loft floor',floor)
    # Real section envelopes for the changed tubes.
    def tube(n,a,b,plane,size,t):
        dx,dy,dz=np.subtract(b,a)
        mid=np.mean([a,b],axis=0)
        length=np.linalg.norm([dx,dy,dz])
        pitch=np.degrees(np.arctan2(dz,dx if plane=='xz' else dy))
        def bar(w,l):
            return (box(0,0,0,l,w,w).rotate((0,-pitch,0)) if plane=='xz' else
                    box(0,0,0,w,l,w).rotate((pitch,0,0)))
        put(n,(bar(size,length)-bar(size-2*t,length+1)).translate(mid),
            'braced-east' if n==NEW else 'north-d' if n==NORTH else 'slope-d','#bc5433')
        members[n].update(width=size,depth=size)
        members[n]['nominal_wall_in']=.1875
        g['sections'][n]='HSS3X3X3/16'
        meshes[n]['member']=dict(section=g['sections'][n],classification='braced' if n!='E.slope' else 'frame')
    members[NEW]=dict(start=[247.5,2.5,0],end=[247.5,-63,112.5],family='HSS')
    for n in (NORTH,'E.slope',NEW):
        tube(n,members[n]['start'],members[n]['end'],'xz' if n==NORTH else 'yz',3.,.1875)

    # Slotted brace ends. Central gussets connect to the post face, clear of beam seats.
    def gusset(n,post,face,d,yz=False,upper=False,ceiling=105.15):
        start,end=[np.array(members[n][k]) for k in ['start','end']]
        a=1 if yz else 0
        x0=start[1-a]
        def pad(u,h):
            return box(x0,u,h,.25,.1,.1) if yz else box(u,x0,h,.1,.25,.1)
        z=ceiling-.2 if upper else .4
        sign=-1 if upper else 1
        # Keep a free plate extension at the post and engage the brace slot.
        p=M.batch_hull([pad(face+d*.05,z),pad(face+d*.05,z+sign*20),
                        pad(face+d*13,z+sign*11),pad(face+d*12,z+sign*22)])
        name=n+' to '+post
        plate(name,p,n,post,group='gussets')
        put(n,objs[n]-p)
    for n,idx,lo,hi,zmin,zmax in [
            (NEW,1,-58.5,-2,1,103),
            (NORTH,0,-29.5,35.85,1,104),
            ('BR-W-2',1,189.5,263.5,1,104),
            ('BR-S-1',0,158.5,243,1,103),
            ('BR-S-2',0,158.5,243,1,104),
            ('W.rear.brace',1,189.5,263.5,121,228),
            ('BR-N-2',0,-29.5,35.85,121,223)]:
        shorten(n,idx,lo,hi)
        shorten(n,2,zmin,zmax)
    gusset(NEW,'E-S3',0,-1,True)
    gusset(NEW,'E-S2',-60.5,1,True,True)
    gusset(NORTH,'W4',-31.5,1)
    gusset(NORTH,'N1',37.85,-1,upper=True)
    gusset('BR-W-2','W4',265.5,-1,True)
    gusset('BR-W-2','W3',187.5,1,True,True)
    gusset('BR-S-1','S1',156.5,1)
    gusset('BR-S-1','E-S2',245,-1,upper=True)
    gusset('BR-S-2','S1',156.5,1,upper=True)
    gusset('BR-S-2','E-S2',245,-1)
    for n,p0,p1,face,d,yz,z0,z1 in [('BR-N-2','N1','W4',37.85,-1,False,118.5,226),
                                    ('W.rear.brace','W3','W4',187.5,1,True,118.5,229)]:
        front=265.5 if yz else -31.5
        u,v=[members[n][s] for s in ['start','end']]
        a=u[1-int(yz)]
        def endplate(x,sg,h,r,post):
            def pad(y,z):
                return box(a,y,z,.25,.1,.1) if yz else box(y,a,z,.1,.25,.1)
            p=M.batch_hull([pad(x+sg*b,h+r*c) for b,c in ((.05,1),(.05,17),(12,10),(11,19))])
            plate(n+' to '+post,p,n,post,group='gussets')
            put(n,objs[n]-p)
        endplate(face,d,z0,1,p0)
        endplate(front,-d,z1,-1,p1)

    # Continuous posts and horizontal bottom chord. Upper framing ends at their faces.
    shorten('BR-NU-1',0,132,207)
    shorten('BR-NU-1',2,121,228)
    for tag,post,x,d,h,r in [('low','N-M',128.8625,1,119.5,1),('top','N2',209,-1,229,-1)]:
        p=M.batch_hull([box(x+d*b,268,h+r*c,.1,.25,.1)
                        for b,c in ((.05,.3),(.05,18),(12,10),(11,19))])
        plate('NE brace '+tag,p,'BR-NU-1',post,group='gussets')
        put('BR-NU-1',objs['BR-NU-1']-p)
    shorten('R-W1',0,-31.5,209)
    shorten('BE.upper',1,5,265.5)
    for y in (71,185):
        put('BE.upper',objs['BE.upper']-box(211.5,y,160,10,5,24))
    contacts.extend([('BE.upper',k) for k in ('S3','E.clerestory','E.W3','N2')])
    shorten('CT.bottom',0,-31.5,209)
    for n in ('W1','S3'):
        contacts.append(('R-W1',n))
    for n in ('W2','E.clerestory'):
        contacts.append(('CT.bottom',n))
    for i in range(1,6):
        n='CT.mullion.'+str(i)
        shorten(n,2,209.77126,230.32)
        contacts.extend([(n,'CT.bottom'),(n,'CT.top')])
    for n,a,b,j in [('CT.diag.W',-31.5,5.666667,'CT.mullion.1'),('CT.diag.E',171.833333,209,'CT.mullion.5')]:
        shorten(n,0,a,b)
        shorten(n,2,209.77126,230.32)
        contacts.extend([(n,j),(n,'W2' if n.endswith('W') else 'E.clerestory')])
    for n,post,head in [('W.slope','W1','W2'),('E.slope','S3','E.clerestory')]:
        x=members[n]['start'][0]
        shorten(n,1,-63,68.5)
        # Welded saddle within the roof envelope at S3/W1. Terminate the two tubes
        # at the outer faces, no notch through a tube wall.
        zone=box(x,2.5,163,6,5,16)
        pitch=np.degrees(np.arctan2(208.52116046-119.69973556,134))
        block=box(0,0,0,3,14,7).rotate((pitch,0,0)).translate((x,2.5,163.11618-2/np.cos(np.radians(pitch))))
        plate(n+' saddle',block^box(x,2.5,166.11618,4,5,6),post,n,group='shoes')
        put(n,objs[n]-zone)
        contacts.extend([(n,post),(n,head)])
        # Sloped toe fittings take the last inches at the eave.
        bottom=119.6996063 if n=='W.slope' else 118.5
        foot=box(x,-61.75,120,5,2.5,10)
        stub=box(0,0,0,3,12,6).rotate((pitch,0,0)).translate((x,-63,119.69974-1.5/np.cos(np.radians(pitch))))
        plate(n+' heel',stub^foot^box(x,-62,bottom+4,6,10,8),n,'SW0' if n=='W.slope' else 'B-SO',group='shoes')
        put(n,objs[n]-foot)
    # R-W1 is tangent to the rafter underside only on its centerline. A shaped
    # transition between square-cut ends bears on the intact top flange.
    for n in [k for k in members if k.startswith('RS @')]:
        shorten(n,1,-61.005,69.75)
        x=members[n]['start'][0]
        # A tapered bearing block over B-SO joins the eave to each rafter.
        toe=box(0,0,0,2,10,6).rotate((pitch,0,0)).translate((x,-63,119.69974-2/np.cos(np.radians(pitch))))
        plate(n+' heel',toe^box(x,-62.0025,121.5,3,1.995,6),n,'B-SO',group='shoes')
        zone=box(x,2.5,163,3,6,14)
        block=box(0,0,0,2,15,8).rotate((pitch,0,0)).translate((x,2.5,163.11618-3/np.cos(np.radians(pitch))))
        fitting=(block^zone)-box(x,2.5,156.916535433,6,5,10)
        # Retain the rafter section over the short south overhang of the shoe.
        fitting=(fitting^box(x,2.75,166.916535433,4,5.5,10))+(objs[n]^box(x,-.25,163,4,.5,12))
        plate(n+' shoe',fitting,n,'R-W1',group='shoes')
        put(n,objs[n]-zone)
        contacts.append((n,'CT.bottom'))


    # Preserve the bounding volume for the architectural walls. Separate steel
    # clashes, fit-up conflicts and contact checks in the issue register.
    for n,s in review['seats'].items():
        contacts.extend((n,i) for i in s)
    for j in review['joints']:
        contacts.extend((j['tab'],j[k]) for k in ['through','end'])
    contacts.extend(('J097 post cap',n) for n in ['West wall post','BWI'])
    contacts.extend(('Loft floor',k) for k,m in members.items() if m['family']=='wood')
    contacts.extend(('Brace crossing '+s,n) for s in ['outside','inside'] for n in ['BR-S-1','BR-S-2'])
    gaps=[(i,j,round(objs[i].min_gap(objs[j],1),4)) for i,j in sorted(set(contacts)) if objs[i].min_gap(objs[j],1)>.001]
    print('Contact gaps',gaps)
    review['contacts']=sorted(set(contacts))
    review['contact_gaps']=gaps
    boxes={k:np.array(o.bounding_box()) for k,o in objs.items()}
    hits=[]
    for k,n in combinations(sorted(boxes),2):
        a,b=boxes[k],boxes[n]
        if np.all(np.minimum(a[3:],b[3:])-np.maximum(a[:3],b[:3])>1e-6):
            v=(objs[k]^objs[n]).volume()
            if v>.001:
                hits.append([k,n,round(v,4)])
    review['other_intersections_in3']=hits
    print('Interferences',len(hits))
    print('Edited items',[(i,j,v) for i,j,v in hits if i in changes or j in changes][:40])
    return page,data,quantum,view,meshes,g


if __name__=='__main__':
    build()
