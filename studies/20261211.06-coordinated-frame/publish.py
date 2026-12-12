"""Rebuild the review viewer from the selected assembly without changing its navigation."""
from physical import *
from handoff import action_table,csvfile,PRIMARY,RUNS
from collections import Counter


def fit(g,meshes,original):
    review=g['joint_review']
    changes=review['volumes_in3']
    conflicts=review['other_intersections_in3']
    assert not review['contact_gaps']
    assert all(i not in changes and j not in changes for i,j,_ in conflicts)
    assert all(any(n.startswith(('Hip','Cross','Cap','Center','west end','east end','Lower ridge')) for n in (i,j)) for i,j,v in conflicts)
    parts=set(g['members'])|set(changes)
    objs={k:solid(meshes[k]) for k in sorted(parts)}
    solids={k:solid(original[k]) for k in sorted(parts.intersection(original))}
    rows=[]
    def red(label,obj,group):
        shape=obj.to_mesh64()
        mm=trimesh.Trimesh(shape.vert_properties[:,:3]*25.4,shape.tri_verts,process=False)
        meshes[label]=cad.pack_mesh(cad.Part(label,group,'study','#f12b2c'),mm)
    for a,b,v in conflicts:
        rows.append(('supplier roof',a,b,v,v))
        red('Roof fit · '+a+' / '+b,objs[a]^objs[b],'roof-check')
    for a,b in combinations(sorted(solids),2):
        if a not in changes and b not in changes:continue
        v=(solids[a]^solids[b]).volume()
        if v>.001:rows.append(('resolved',a,b,round(v,4),0))
    ignored=[]
    for k in sorted(set(original)-parts):
        try:
            o=solid(original[k])
        except (ValueError,AssertionError,RuntimeError,prior.mf.ManifoldError) as e:
            ignored.append(k)
            continue
        if k.startswith(('Existing upper','Trial opening')):continue
        for n,obj in objs.items():
            if n=='Loft floor':continue
            hit=o^obj
            v=hit.volume()
            before=(o^solids[n]).volume() if n in solids else 0
            if max(v,before)<=.001: continue
            tag=('wall' if k=='Walls' else 'glazing' if k=='Glazing' else
                 'roof skin' if meshes[k]['category']=='roofs' else 'clearance')
            rows.append((tag,n,k,round(before,4),round(v,4)))
            if v>.001 and (tag=='glazing' or tag=='clearance' or (n in changes and tag=='wall')):
                red(k+' · '+n,hit,'wall-check' if tag=='wall' else 'clear-check')
    review['omitted_non_solid']=ignored
    review['fit_counts']=dict(Counter(row[0] for row in rows if row[4]>.001))
    review['resolved']=sum(row[0]=='resolved' for row in rows)
    csvfile(OUT/'fit.csv','group part other before_in3 after_in3',rows)
    print('Fit',review['fit_counts'],review['resolved'],'omitted',len(ignored))
    print('Equipment',[(a,b,v-w) for tag,a,b,w,v in rows if tag=='clearance' and v-w>.001][:16])
    print('Glazing',[(a,b,v-w) for tag,a,b,w,v in rows if tag=='glazing' and v-w>.001][:12])
    print('Net glass',sum(v-w for tag,a,b,w,v in rows if tag=='glazing'))
    print('New hardware',sum(v*490/1728 for n,v in changes.items() if n not in original and n!=NEW))


def publish():
    OUT.mkdir(exist_ok=True)
    page,data,quantum,view,meshes,g=build()
    actions,bases=action_table()
    graph(g,actions)
    g['frame_version']=HERE.name
    g['springs']=PRIMARY['deployed-20-review']['springs']
    g['spring_basis']='Nominal deployed 20 run, sensitivity only. Spring peaks are unsigned.'
    original=json.loads(data.group(3))
    assert set(g['members'])==set(PRIMARY['deployed-20-review']['members'])
    for n,m in PRIMARY['deployed-20-review']['members'].items():
        assert g['sections'][n]==m['section'],n
    from stations import generate
    generate(g,actions)
    fit(g,meshes,original)
    review=g['joint_review']
    changes=review['volumes_in3']
    meshes['B-1'].update(category='b1',color='#ad569a')
    for key in ('E-S2','E-S3'):
        meshes[NEW+' to '+key].update(category='east-gussets')
    for k in ('E-S2','E-S3','E-N2'):
        meshes[k].update(category='east-posts',color='#b96b29')
    for k in ('W4','W3','BR-W-2'):
        meshes[k].update(category='west-frame',color='#677080')
    view.update(title='Garage frame',sub='Connection review  ·  11 Dec 2026',
                dims='Study only. Accepted layout in place. Hardware, diaphragm and foundations require engineering.',
                models=[dict(label='Accepted model',href='../'+SOURCE.name+'/garage-3d.html')],
                prior={k:original[k] for k in changes if k in original},bases=bases)
    fields=f'const MESH_Q={quantum}; const VIEW={json.dumps(view)}; const MESHES={json.dumps(meshes)};'
    page=page[:data.start()]+fields.replace('</','<\\/')+page[data.end()-len('</script>'):]
    page=page[:page.index('<section aria-label="Post at B-2">')]+(HERE/'panel.html').read_text()+page[page.index('    <section class="joint-info"'):]
    items=[dict(id=k,label=label,mode='off' if k.endswith('-check') else 'on') for k,label in [
        ('tabs','Shear plates and ribs'),('fasteners','Bolt sets'),('b1','B-1'),('seats','Joist seats'),
        ('joists','Wood joists'),('gussets','Brace plates'),('shed-x','South diagonals'),('east-beam','East edge beam'),
        ('east-posts','East posts'),('braced-east','East diagonal'),('east-gussets','East brace plates'),('north-d','North diagonal'),
        ('west-frame','West braced bay'),('slope-d','East roof slope'),('shoes','Roof transitions'),
        ('wall-check','Wall overlaps'),('roof-check','Supplier roof fit'),('clear-check','Glass and equipment')]]
    group=json.dumps(dict(id='changes',name='Review parts',items=items))
    page=page.replace('  const GROUPS = [','  const GROUPS = [\n    '+group+',')
    page=page.replace('      locatePost();','      locatePost(); placeJ78();')
    page=page.replace('  resize(); applyTheme();',(HERE/'review.js').read_text()+'\n  resize(); applyTheme();')
    page=page.replace("applyCut(); postView('whole');","applyCut(); selectFrame('whole');")
    page=page.replace("selectFrame('whole');\n})();","selectFrame(Object.hasOwn(detailViews,location.hash.slice(1)) ? location.hash.slice(1) : 'whole');\n})();")
    page=page.replace("const outlines = postItems.map(item", "const outlines = postItems.concat(ITEMS.filter(it=>['north-d','braced-east'].includes(it.id))).map(item")
    page=page.replace('Accepted garage · West wall post at B-2','Garage · Coordinated framing study')
    (OUT/'garage-3d.html').write_text(page)
    (OUT/'geometry.json').write_text(json.dumps(g,indent=2,allow_nan=False)+'\n')
    manifest=dict(release=HERE.name,status='Review study only. The selection remains '+SOURCE.name,
                  entrypoint='garage-3d.html',results='results.html',geometry='geometry.json',
                  baseline='../'+SOURCE.name+'/garage-3d.html',study='../../studies/'+HERE.name+'/README.md',
                  generator='../../studies/'+HERE.name+'/publish.py')
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    publish()
