"""Physical fit study in inches, independent of the approved layout."""
from analysis_review import HERE, XJOIST, NAME, CROSS, B1A, B2, HEAD
from generate import cad, solid, PAYLOAD, ROOT, mf, np, trimesh, json

SOURCE = ROOT/'viz/20261211.04-accepted-b2-post'
OUT = ROOT/'viz'/HERE.name
M = mf.Manifold
WEB = round(.11*2540)/2540  # match the packed web surface
Z = 112.5


def box(cx,cy,cz,dx,dy,dz):
    return M.cube((dx,dy,dz),center=True).translate((cx,cy,cz))


def pin(x,y,z,r,h,ns=24):
    return M.cylinder(h,r,r,ns,center=True).rotate((-90,0,0)).translate((x,y,z))


def build():
    page = (SOURCE/'garage-3d.html').read_text()
    data = PAYLOAD.search(page)
    quantum,view,meshes = data.groups()
    view, meshes = json.loads(view), json.loads(meshes)
    g = json.loads((SOURCE/'geometry.json').read_text())
    objs = {k:solid(meshes[k]) for k in g['members']}
    changes = {}
    joints = []

    def put(name, obj, group=None, color=None):
        old = meshes.get(name,{})
        mesh = obj.to_mesh64()
        mm = trimesh.Trimesh(mesh.vert_properties[:,:3]*25.4,mesh.tri_verts,process=False)
        part = cad.Part(name,group or old['category'],'study',color or old['color'])
        meshes[name] = cad.pack_mesh(part,mm)
        if 'member' in old:
            meshes[name]['member'] = old['member']
        objs[name] = solid(meshes[name])
        changes[name] = round(objs[name].volume(),4)

    def joint(tag, main, incoming, y, sides, angle=0):
        # Local X along incoming beam. BWI is the through member except at its ends.
        def locate(obj):
            return obj.rotate((0,0,angle)).translate((3.75,y,Z))
        beam = objs[incoming] - locate(box(0,0,0,1.10,10,18))
        for sign in (-1,1):
            cut = box(0,0,sign*6.25,4.6,10,2)
            for side in sides:
                cut += pin(side*2.3,0,sign*5.5,.25,8)
            beam -= locate(cut)
        for side in sides:
            label = tag + (' east' if side>0 else ' west') if not angle else tag
            tab = box(side*(WEB+3.75)/2,WEB+.15625,0,3.75-WEB,.3125,8.75)
            bolts = M()
            for h in (-2.875,0,2.875):
                x = side*2.25
                hole = pin(x,0,h,.35,4)
                tab -= hole
                beam -= locate(hole)
                bolts += pin(x,.19,h,.3125,1.42)
                for y0 in (-WEB-.195, WEB+.3125+.195):
                    bolts += pin(x,y0,h,.564,.39,6)
            put(label+' plate',locate(tab),'tabs','#edb941')
            put(label+' bolts',locate(bolts),'fasteners','#454d63')
            joints.append(dict(station=tag,through=main,end=incoming,side=side,axis_in=[3.75,y,Z],
                tab=label+' plate',bolt_set=label+' bolts',bending='released',twist='retained in FEM'))
        put(incoming,beam)
        assert abs((objs[main]^objs[incoming]).volume())<.001

    joint('J078','BWI','B-1A',B1A.y,[-1,1])
    joint('J097','BWI','B-2',B2.y,[-1,1])
    joint('B-1 tee','BWI','B-1',71,[1])
    joint('South end','B-S','BWI',2.5,[1],90)
    joint('North end','B-N','BWI',268,[-1],90)
    put(NAME,objs[NAME]-box(3.75,185,107,10,10,2))
    put('J097 post cap',box(3.75,185,106.25,4,4,.5),'tabs','#edb941')
    for n in (NAME,'BWI'):
        assert objs[n].min_gap(objs['J097 post cap'],1)<.001
    g['members'][NAME]['end'][2] = 106.
    g['west_post'].update(head='Trial cap at Z106 to 106.5. Released bearing with rigid offset to axes.')
    joists = [k for k,m in g['members'].items() if m['family']=='wood']
    seats = {}
    for name in joists:
        m = g['members'][name]
        x = XJOIST.get(name,m['end'][0])
        a,b = sorted([m['start'][1],m['end'][1]])
        put(name,box(x,(a+b)/2,114.875,1.5,b-a-4.5,7.25),'joists','#bf8850')
        m.update(start=[x,a+2.25,114.875],end=[x,b-2.25,114.875])
        for y,d in [(a,1),(b,-1)]:
            front = y+d*WEB
            length = 4.25-WEB
            seat = box(x,front+d*length/2,111.125,2.5,length,.25)
            seat += box(x,front+d*.125,110,2.5,.25,2.5)
            label = name+(' south seat' if d==1 else ' north seat')
            put(label,seat,'seats','#1e9c95')
            support = {2.5:'B-S',71:'B-1',128:'B-1A',185:'B-2',268:'B-N'}[y]
            seats[label] = [name,support]
            assert all(objs[label].min_gap(objs[k],1)<.001 for k in seats[label]),label
    assert len(seats)==108
    # Break the descending HSS either side of the rising one and bridge both faces.
    t = 106.5/219
    x,y,z = 154+93.5*t,-63,112.5*t
    cut = box(0,0,0,70,6,3).rotate((0,-np.degrees(np.arctan2(112.5,93.5)),0))
    put('BR-S-2',objs['BR-S-2']-cut.translate((x,y,z)),'shed-x','#cb5b35')
    put('BR-S-1',objs['BR-S-1'],'shed-x','#387bb2')
    for side in (-1,1):
        key = 'Brace crossing '+('outside' if side<0 else 'inside')
        put(key,box(x,y+side*1.375,z,12,.25,12),'gussets','#edb941')
        assert all(objs[key].min_gap(objs[n],1)<.001 for n in ('BR-S-1','BR-S-2'))
    assert len(objs['BR-S-2'].decompose())==2
    assert len(objs['B-1A'].decompose())==len(objs['B-2'].decompose())==2

    # Interferences after the viewer's 0.01 mm vertex rounding.
    bounds = {k:np.array(o.bounding_box()) for k,o in objs.items()}
    clashes = []
    for k in changes:
        a = bounds[k]
        for n,b in bounds.items():
            if k==n or (n in changes and n<k):
                continue
            if np.all(np.minimum(a[3:],b[3:])-np.maximum(a[:3],b[:3])>1e-6):
                v = (objs[k]^objs[n]).volume()
                if v>.001:
                    clashes.append([k,n,round(v,4)])
    print('Interferences',clashes[:25],len(clashes))
    g['joint_review'] = dict(joints=joints,seats=seats, volumes_in3=changes,
        shed=dict(point=[x,y,z],node=CROSS,through='BR-S-1',cut='BR-S-2'),
        other_intersections_in3=clashes)
    return page,data,quantum,view,meshes,g


if __name__=='__main__':
    build()
