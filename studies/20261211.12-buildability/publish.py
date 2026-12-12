"""Attach verified results and trial solids to the complete garage viewer."""
from shop_fit import *
from shop_report import write,csvfile
from stock import study
import csv
import re

ACCEPT='../'+t.ACCEPTED.name+'/garage-3d.html'
def audit(prefix_name,g,objects,mesh,view,page,old,frame,hardware,changed,near,fit,sockets):
    rv=g['joint_review']
    _,_,base=read(t.ACCEPTED)
    accepted={k:unpack(v) for k,v in base.items() if v['category']!='crane'}
    # Include changes made in the earlier east-transfer trial as well.
    changed=changed|{k for k in frame if k in accepted and
                     abs(objects[k].volume()-accepted[k].volume())>.001}
    old=accepted
    rv['contacts']+=near
    checks,existing,context=[],[],[]
    for p,q in rv['contacts']:
        gap=objects[p].min_gap(objects[q],2)
        assert gap<.001,(p,q,gap)
        checks.append(dict(a=p,b=q,gap_in=gap))
    for i,j in itertools.combinations(sorted(frame),2):
        if i not in changed and j not in changed:continue
        v=(objects[i]^objects[j]).volume()
        if v>.001:
            before=(old[i]^old[j]).volume() if i in old and j in old else 0.
            assert v<=before+.001,(i,j,v,before)
            existing.append(dict(a=i,b=j,original_in3=before,trial_in3=v))
    for i in sorted(set(objects)-frame):
        for j in sorted(changed):
            volume=objects[i]^objects[j]
            vol=volume.volume()
            if vol>.001:
                orig=(old[i]^old[j]).volume() if i in old and j in old else 0.
                context.append(dict(scene=i,part=j,trial_in3=vol,accepted_in3=orig,
                           change='increased' if vol>orig+.001 else 'existing',
                           **dict(zip(('x1','y1','z1','x2','y2','z2'),volume.bounding_box()))))
    # Separate exact intersections, never part of the frame or takeoff.
    for row in context:
        if row['change']!='increased':continue
        i,j=row['scene'],row['part']
        key=j+' ∩ '+i
        color='#b53090' if i=='Walls' else '#e64919'
        mesh[key]=dict(packed(key,objects[i]^objects[j],color),category='conflict')
    for (prefix,side,z),item in sockets.items():
        if prefix.startswith('Cross'):
            for n in ['Glazing','Walls']:
                assert (objects[n]^item).volume()<=.001
        for n in frame:
            if n!=prefix+' fasteners':
                assert (objects[n]^item).volume()<=.001,(prefix,side,z,n)
    # Limited approach check against station steel, before trusses, roof,
    # cladding, stored items or temporary works. No sequencing approval.
    early={n for n in frame if objects[n].bounding_box()[5]<145 or n in
           ('W1','S3','N2','W4','N1','W3','W2') or n in hardware and
           n.endswith((' tab',' pad')) and not n.startswith('Cross')}
    attempts=[]
    for mark,group,offset in [(RW,{RW},[0,1,0]),
              (U,{U,*POST}|{k for k in hardware if k.endswith((' seat',' ribs',' high clip'))},[-1,0,0])]:
        unit=mf.Manifold.batch_boolean([objects[k] for k in sorted(group)],mf.OpType.Add)
        obstacle=sorted(early-group)
        for step in range(73):
            trial=unit.translate(np.array(offset)*step/4)
            hits=[n for n in obstacle if (objects[n]^trial).volume()>.001]
            assert not hits,(mark,step,hits)
        attempts.append(dict(unit=mark,parts=sorted(group),offset=offset,stations=73,against=len(obstacle)))
        early|=group
    pieces=[dict(part=k,lb=objects[k].volume()*.2836) for k in sorted(hardware)]
    status=dict(hardware_lb=sum(p['lb'] for p in pieces),parts=len(pieces),modified=len(changed),
                frame_shapes=len(frame),contacts=len(checks),hardware_contacts=len(near),
                new_steel_overlaps=0,existing_pairs_touched=len(existing),scene_intersections=len(context),
                increased=sum(x['change']=='increased' for x in context),
                tool_probes=len(sockets),side_approach=attempts,previous_rail_gap_in=fit)
    csvfile(prefix_name+'contacts',checks)
    csvfile(prefix_name+'existing',existing)
    csvfile(prefix_name+'scene',context)
    csvfile(prefix_name+'parts',pieces)
    write(prefix_name+'fit.json',status)
    write(prefix_name+'stock.json',study(objects,g['sections']['R-W4']))
    # The source's station register and older cut-list notes refer to the
    # previous geometry. Keep only matching contact data in this export.
    g['joint_review']={k:rv[k] for k in ('contacts','volumes_in3','seats','seat_updates')}
    g['joint_review']['trial']=status
    print(status)

def open_csv(file):
    with (OUT/(file+'.csv')).open() as f:return list(csv.DictReader(f))

def viewer(option='repeat'):
    prefix='' if option=='repeat' else option+'-'
    args=assembly(option)
    audit(prefix,*args)
    g,objects,mesh,view,page,old,frame,hardware,changed,near,fit,sockets=args
    spec=open_csv(prefix+'stiffness')
    g['links']=[row for row in g['links'] if not any(set(row[:2])=={v['point'],v['site']} for v in spec)]
    g['finite_joints']=spec
    for v in spec:
        assert v['site'] in g['nodes'] and v['point'] in g['nodes']
    g.update(status='Separate trial, no fabrication approval',frame_version=HERE.name,
             graph_basis='Six-axis links in finite_joints. Roll transfer is finite at the field tabs. Roof contacts are schematic.')
    best={}
    for v in open_csv('members'):
        if v['option']!=option or v['run'] not in PRIMARY:continue
        mark=v['member']
        if mark not in best or float(best[mark]['ratio'])<float(v['ratio']):best[mark]=v
    assert len(best)==191
    csvfile(prefix+'envelope',[dict(member=k,section=v['section'],basis=v['basis'],run=v['run'],case=v['combo'],
                    mode=v['mode'],ratio=round(float(v['ratio']),5),warnings=v['warnings']) for k,v in sorted(best.items())])
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as work:
        (Path(work)/'members.csv').write_text((OUT/(prefix+'envelope.csv')).read_text())
        with patch.object(ac,'SOURCE',Path(work)):
            paint=ac.member_colors(g,view)
    for k,p in paint.items():
        if k in (U,RW,*POST):
            kind='simple' if k in (U,RW) else 'unassigned'
            p['member']['classification']=kind
            p['colors']['connection']=view['connection'][kind]
        p['colors']['trial']=('#097965' if k in (RW,U,'B-2') else '#cf632e' if k in POST else
               '#2968b2' if k in RIM else '#8349a3' if k in STUDY['selected'] else
               '#516977' if k in ('W1','N2','S3','W4') else '#cbd3d6')
        mesh[k].update(p)
    view.update(title='Lighter garage trial',sub='Review only · December 12, 2026',
            dims='W12×19 at R-W1, BE.upper and B-2. Full-span bending check uses Cb. Joint stiffness and clearances need verification.',
            models=[dict(label='Accepted model',href=ACCEPT)],initialColor='trial')
    page=ac.PAYLOAD.sub('/* data here */</script>',page)
    page=page.replace('../../'+t.ACCEPTED.name+'/garage-3d.html',ACCEPT)
    page=page.replace('../index.html#match19','index.html').replace('Compare the load paths','Compare weights and joints')
    page=page.replace('Matching W12×19 · Roof corner study','Lighter garage · Joint review')
    page=page.replace('value="trial">East frame','value="trial">Proposed changes')
    page=page.replace('>S3 base<','>S3 joint<')
    page=page.replace('<button class="btn" data-inspect="full">','''<button class="btn" data-inspect="shoe">Roof clips</button>
        <button class="btn" data-inspect="rail">Rail end</button>
        <button class="btn" data-inspect="full">''')
    page=page.replace("if (['corner','rw'","if (['rail','shoe','corner','rw'")
    page=page.replace("else if (!tag) inspect('corner')","else if (!tag) inspect('full')")
    page=page.replace('Full trial · Select East frame for the transfer girder','Separate trial · Choose S3 joint or E.clerestory for details')
    page=page.replace('East transfer trial ·','Lighter garage trial ·')
    page=re.sub(r"      legend.innerHTML = '<b style=.*?Green.*?';", """      legend.innerHTML = '<b style="color:#097965">Green</b> · Three W12×19 marks<br><b style="color:#2968b2">Blue</b> · Four W8×18 perimeter beams<br><b style="color:#8349a3">Purple</b> · Nine thinner 5 in tubes<br><b style="color:#cf632e">Orange</b> · Two short posts<br>Gray rails keep W8×24. Hardware has no capacity color.';""",page)
    page=page.replace('      corner: [90,',"""      shoe: [213,103,158,48, .44,-1,.14, 'Lean-to high ends · Filled return to the web'],
      rail: [64.5,74,234,43, .93,.61,-.22, 'Runway web connection · Supplier review required'],
      corner: [90,""")
    cameras={'south':"211.5,4,156,52, -.92,1.2,.28, 'S3 · Same three-bolt pattern on both beams'",
             'north':"211.5,263,156,46, .96,-.65,.18, 'N2 · Plate behind the tab spreads force into the tube'",
             'cler':"211.5,71,159,51, -1,-.46,.35, 'Clerestory · Trial seat and two rib pairs'",
             'post':"211.5,185,160,51, -1,.44,.29, 'E.W3 · Tension transfer needed at both ends'"}
    for k,w in cameras.items():
        page,n=re.subn('      '+k+r': \[211.5,.*?\]', '      '+k+': ['+w+']',page)
        assert n==1
    page=page.replace("{id: 'frame', label: 'Frame'},","""{id: 'frame', label: 'Frame'},
      {id: 'conflict', label: 'Fit issues', note: 'Increased overlaps with scene', mode: 'off'},""")
    more='<button class="btn" data-inspect="glass">Glass fit</button><button class="btn" data-inspect="skin">Seat fit</button>'
    if option=='repeat':more+='<button class="btn" data-inspect="opening">North fit</button>'
    page=page.replace('<button class="btn" data-inspect="full">',more+'<button class="btn" data-inspect="full">')
    page=page.replace('      shoe: [213,',"""      glass: [64.5,74,234,37, .83,.53,-.25, 'Orange · Web plate inside glazing envelope. Bolts clear.'],
      skin: [211.5,185,161,48, -.59,1,.52, 'Orange · Roof and storage overlaps. Magenta · Wall envelope.'],
      opening: [75,266,230,85, .15,-1,-.26, 'Orange · R-W4 extends 0.21 in into the north opening.'],
      shoe: [213,""")
    page=page.replace("if (['rail','shoe'","if (['glass','skin','opening','rail','shoe'")
    page=page.replace("    const [x,y,z,r,a,b,c,label]=views[key];","""    if (['glass','skin','opening'].includes(key)) {
      for (const item of ITEMS) {
        item.mode=item.id==='conflict' ? 'on' : item.id==='frame' ? 'ghost' : 'off';
        applyItem(item);
      }
      syncPresets();
    }
    const [x,y,z,r,a,b,c,label]=views[key];""")
    page=page.replace('Click a member for its check.','Click a member for its check. W12 upper pair uses Cb and assumed restraint.')
    if option=='clearance':
        view.update(title='Full opening trial')
        page=page.replace('Four W8×18 perimeter beams','Four original W8×24 perimeter beams').replace('Lighter garage','Full opening')
    if W=='W12X22':
        view.update(title='W12×22 · '+view['title'].replace(' trial',''),
            dims='Trial W12×22 at R-W1, BE.upper and B-2. Full-span Cb = 1. Verify end restraint, joints and clearances.')
        view['models'][0]['href']='../'+ACCEPT
        page=page.replace('W12×19','W12×22').replace('uses Cb and','uses Cb = 1 and')
        page=page.replace('href="index.html"','href="../index.html#uniform-'+option+'"').replace('href="'+ACCEPT+'"','href="../'+ACCEPT+'"')
    encode=lambda v:json.dumps(v,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    page=page.replace('/* data here */',f'const MESH_Q={ac.cad.MESH_QUANTUM}; const VIEW={encode(view)}; const MESHES={encode(mesh)};')
    (OUT/(prefix+'garage-3d.html')).write_text(page)
    write(prefix+'geometry.json',g)
    with TemporaryDirectory() as check:
        (Path(check)/'garage-3d.html').write_text(page)
        _,v,seen=read(Path(check))
    assert set(mesh)==set(seen) and v['models']==view['models']
    assert all(seen[k]['member']['dcr']==round(float(r['ratio']),5) for k,r in best.items())
    print('member colors',len(paint),'all objects',len(seen))

if __name__=='__main__':
    viewer()
    viewer('clearance')
