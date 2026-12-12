"""Package a stand-alone study, solved physical member graph and comparison viewer."""
from collections import defaultdict
import csv
from detail import HERE, SOURCE, OUT, cad, solid, build, np, json, trimesh
from analysis_review import HEAD, CROSS, JOINTS


def graph(g, data):
    incidence = defaultdict(set)
    segments, links, releases = [],[],{}
    for i,j in zip(data['ends'][::2],data['ends'][1::2]):
        assert i['element']==j['element'] and i['side']=='i' and j['side']=='j'
        member,a,b = i['member'],i['node'],j['node']
        if member:
            segments.append([member,a,b])
            for n in (a,b):
                incidence[n].add(member)
        else:
            links.append([a,b,i['element']])
        if any(i['released']+j['released']):
            releases[i['element']] = [i['released'],j['released']]
    ends = {e['node'] for e in data['ends']}
    for q in data['quads'].values():
        ends.update(q)
    nodes = {n:dict(x=x,y=y,z=z,support=n in data['bases'],members=sorted(incidence[n]))
             for n,(x,y,z) in data['nodes'].items() if n in ends}
    assert set(g['members'])=={m for m,_,_ in segments}
    assert len([n for n in nodes if 'crane' in n])==4
    assert len(data['bases'])==12 and nodes[HEAD]['z']==106 and nodes[CROSS]['members']==['BR-S-1','BR-S-2']
    assert not set(frozenset([a,b]) for a,b,_ in links).intersection(frozenset([a,b]) for _,a,b in segments)
    for name in ('W3','E.W3','W.rear.brace','BE.upper'):
        start,end = [np.array(g['members'][name][k]) for k in ('start','end')]
        length = sum(np.linalg.norm(np.subtract(data['nodes'][a],data['nodes'][b])) for m,a,b in segments if m==name)
        assert abs(length-np.linalg.norm(end-start))<1e-5,name
    assert sum((e['member'],e['node']) in JOINTS and all(e['released'][4:]) for e in data['ends'])==5
    g.update(nodes=nodes,segments=segments,links=links,releases=releases,quads=data['quads'],
             release_order=['x','y','z','rx','ry','rz'],frame_version=HERE.name,
             graph_basis='Solved physical elements. Local releases in i,j order. Internal FE mesh omitted.',
             status='Study only. Physical cut geometry in viewer. Work points in segments.',
             parent_selection=g.pop('selection'))
    print('graph',len(segments),len(nodes),len(links),len(data['quads']))


def actions(g):
    # Preserve signed, simultaneous component sets in every strength case.
    ref = None
    paths = sorted(HERE.glob('*-review.npz'))
    assert len(paths)==4
    with (HERE/'support-actions.csv').open('w') as supports,(HERE/'end-actions.csv').open('w') as ends:
        base, joints = csv.writer(supports,lineterminator='\n'),csv.writer(ends,lineterminator='\n')
        base.writerow(['run','base','case','east_lb','north_lb','up_lb'])
        joints.writerow(['run','element','side','station','case','local_Fx_lb','Fy_lb','Fz_lb','Mx_lb_in','My_lb_in','Mz_lb_in'])
        for path in paths:
            a = np.load(path)
            d = json.loads(str(a['info']))
            if ref is None:
                graph(g,d)
                ref = d
            for key in ('ends','quads','cases','nodes'):
                assert ref[key]==d[key],key
            for name,rows in d['bases'].items():
                for c,v in zip(d['cases'],rows):
                    base.writerow([path.stem,name,c,*np.round(v,2)])
            for e,rows in zip(d['ends'],a['actions']):
                n,m = e['node'],e['member']
                if n not in {'@3.75,3','@3.75,71','@3.75,128','@3.75,185','@3.75,268',
                             'N1.top','@-34,185','Fascia at 211.5,268 underside',CROSS,HEAD} and not (
                        m in ('Cross W girder','Cross E girder') and e['released'][5]):
                    continue
                for c,v in zip(d['cases'],rows):
                    joints.writerow([path.stem,e['element'],e['side'],n,c,*np.round(v,2)])


def viewer():
    OUT.mkdir(exist_ok=True)
    page,data,quantum,view,meshes,g = build()
    actions(g)
    review = g['joint_review']
    original = json.loads(data.group(3))
    changes = review['volumes_in3']
    # Any remaining positive frame clashes on edited parts must predate this study.
    for k,n,v in review['other_intersections_in3']:
        assert abs((solid(original[k])^solid(original[n])).volume()-v)<.001,(k,n)
    deck,wall,glass = [solid(meshes[k]) for k in ('Loft floor','Walls','Glazing')]
    hits = {}
    for name in changes:
        item = solid(meshes[name])
        assert (deck^item).volume()<.001 and (glass^item).volume()<.001,name
        if name in g['members'] and g['members'][name]['family']=='wood':
            assert item.min_gap(deck,1)<.001
        hit = wall^item
        if hit.volume()>.001:
            hits[name] = round(hit.volume(),3)
            mesh = hit.to_mesh64()
            obj = trimesh.Trimesh(mesh.vert_properties[:,:3]*25.4,mesh.tri_verts,process=False)
            part = cad.Part('Wall overlap · '+name,'wall-check','study','#ed3031')
            meshes[part.name] = cad.pack_mesh(part,obj)
    review['wall_intersections_in3'] = hits
    print('wall hits',len(hits))
    meshes['B-1'].update(category='b1',color='#ae5d9e')
    meshes['BE'].update(category='east-beam',color='#365f89')
    for m in ('E-S2','E-S3'):
        meshes[m].update(category='east-posts',color='#b7713c')
    view.update(title='Loft connections',sub='Frame review  ·  11 Dec 2026',
                dims='Study only. One accepted post at B-2. Trial hardware and cuts.',
                models=[dict(label='Accepted model', href='../'+SOURCE.name+'/garage-3d.html')],
                prior={k:original[k] for k in changes if k in original})
    fields = f'const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};'
    page = page[:data.start()]+fields.replace('</','<\\/')+page[data.end()-len('</script>'):]
    page = page[:page.index('<section aria-label="Post at B-2">')]+(HERE/'panel.html').read_text()+page[page.index('    <section class="joint-info"'):]
    items = [dict(id=k,label=label,mode='off' if k=='wall-check' else 'on') for k,label in [
        ('tabs','Shear plates and cap'),('fasteners','Bolt sets'),('b1','B-1'),('seats','Joist seats'),
        ('joists','Wood joists'),('gussets','Shed gussets'),('shed-x','Shed diagonals'),('east-beam','East edge beam'),('east-posts','Two east posts'),('wall-check','Wall overlaps')]]
    group = json.dumps(dict(id='changes',name='Review parts',items=items))
    page = page.replace('  const GROUPS = [','  const GROUPS = [\n    '+group+',')
    page = page.replace('      locatePost();','      locatePost(); placeJ78();')
    page = page.replace('  resize(); applyTheme();',(HERE/'review.js').read_text()+'\n  resize(); applyTheme();')
    page = page.replace("applyCut(); postView('whole');","applyCut(); selectFrame('whole');")
    page = page.replace("selectFrame('whole');\n})();","selectFrame(location.hash.slice(1) in detailViews ? location.hash.slice(1) : 'whole');\n})();")
    page = page.replace("location.hash.slice(1) in detailViews","Object.hasOwn(detailViews,location.hash.slice(1))")
    page = page.replace('Accepted garage · West wall post at B-2','Frame review · Loft connections')
    (OUT/'garage-3d.html').write_text(page)
    (OUT/'geometry.json').write_text(json.dumps(g,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    viewer()
