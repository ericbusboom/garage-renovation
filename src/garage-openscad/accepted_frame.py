"""Publish the selected coordinated assembly through the regular garage viewer."""
from base64 import b64decode
from itertools import combinations
import json

import manifold3d as mf
import numpy as np
import trimesh

import build as cad
from accepted_utilities import PAYLOAD,ROOT
import brace_ends

VIZ=ROOT/'viz'
TEMPLATE=VIZ/'20261210.05-accepted-utility-layout'
SOURCE=VIZ/'20261211.06-coordinated-frame'
OUT=VIZ/'20261211.07-accepted-frame'
STEEL='#f4f4f1'
DETAILS={'tabs','seats','gussets','east-gussets','fasteners','shoes'}


def read(folder):
    page=(folder/'garage-3d.html').read_text()
    q,v,m=PAYLOAD.search(page).groups()
    assert float(q)==cad.MESH_QUANTUM
    return page,json.loads(v),json.loads(m)


def unpack(item):
    xyz=np.frombuffer(b64decode(item['p']),'<i4').reshape(-1,3)*(cad.MESH_QUANTUM/25.4)
    triangles=np.frombuffer(b64decode(item['i']),f'<u{item["w"]}').reshape(-1,3)
    obj=mf.Manifold(mf.Mesh64(xyz,triangles.astype(np.uint64)))
    assert obj.status()==mf.Error.NoError and obj.volume()>0
    return obj


def revise(g,meshes):
    record=g['joint_review']
    changed=set()
    for name in brace_ends.POSTS:
        for key,obj in brace_ends.make(g,name).items():
            raw=obj.to_mesh64()
            mm=trimesh.Trimesh(raw.vert_properties[:,:3]*25.4,raw.tri_verts,process=False)
            prior=meshes[key]
            part=cad.Part(key,prior['category'],'accepted',prior['color'])
            prior.update(cad.pack_mesh(part,mm))
            changed.add(key)
        g['members'][name]['nominal_wall_in']=brace_ends.WALL[g['sections'][name]]
    objs={k:unpack(meshes[k]) for k in set(g['members']) | set(record['volumes_in3'])}
    for key in changed:
        record['volumes_in3'][key]=round(objs[key].volume(),4)
    record['brace_ends']=brace_ends.check(g,objs)
    assert len(record['brace_ends'])==16
    assert all(objs[i].min_gap(objs[j],1)<.001 for i,j in record['contacts'])
    conflicts=[]
    for i,j in combinations(sorted(objs),2):
        vol=(objs[i]^objs[j]).volume()
        if vol>.001: conflicts.append([i,j,round(vol,4)])
    assert conflicts==record['other_intersections_in3']
    # The original fit counts and the force tables belong to the archived run.
    # Test principal openings and equipment directly against the new solids.
    for k,p in meshes.items():
        if p['category'] not in {'glazing','doors','cabinets','equipment','walkways','workbenches','clearances'}:
            continue
        other=unpack(p)
        for n in changed:
            assert (other^objs[n]).volume()<.001,(n,k)
    record['review_fit_counts_before_slot_correction']=record.pop('fit_counts')
    record['source_analysis']=SOURCE.name
    record['brace_status']='Fit concept. Work points and member sizes retained. No connection capacity assigned.'
    print(len(objs),'solids,',len(record['contacts']),'contacts,',len(conflicts),'retained roof pairs')
    print('Gusset geometry checks passed for',len(record['brace_ends']),'ends')
    return changed


def assembly(g,study,base):
    # Preserve ordinary building, opening and crane controls. The accessories
    # belong to the same group as the steel, including while ghosting or cutting.
    meshes={}
    for name,item in study.items():
        if item['category'].endswith('-check'):
            continue
        if name in g['members']:
            group=base[name]['category'] if name in base else 'frame'
            color=base[name]['color'] if name in base else STEEL
            item.update(category=group,color=color,opacity=1)
            item.pop('colors',None)
            item['member']={'section':g['sections'][name]}
        elif item['category'] in DETAILS:
            item.update(category='frame',color='#646d76' if item['category']=='fasteners' else '#c8cdd0',opacity=1)
        meshes[name]=item
    return meshes


def viewer(template,view,meshes):
    # Start before the post trials. There is only one render of the structure.
    view.update(title='Garage renovation',sub='Accepted assembly · December 11, 2026',
                dims='Coordinated framing. Connection and foundation details are preliminary.',
                hasResults=False,initialColor='white',initialPreset='assembly',
                models=[dict(label='Accepted model',href='garage-3d.html',current=True)])
    def encode(obj):
        return json.dumps(obj,separators=(',',':')).replace('</','<\\/')
    page=PAYLOAD.sub(lambda _: f'const MESH_Q={cad.MESH_QUANTUM}; const VIEW={encode(view)}; const MESHES={encode(meshes)};</script>',template)
    def omit(start,finish):
        nonlocal page
        a=page.index(start)
        page=page[:a]+page[page.index(finish,a):]
    omit('    <section class="joint-info"', '    <div class="ctl" role="group" aria-label="Crane travel">')
    omit('  const frameItem = ITEMS.find(', '  const presetButtons =')
    omit('      <div class="ctl">\n        <label for="color">', '      <div class="presets"')
    omit('  function applyColor(mode)', '  const groupsEl =')
    page=page.replace('      positionJointMarkers();','').replace(
        '    <div class="joint-markers" id="joint-markers" aria-hidden="true"></div>','')
    page=page.replace("applyColor(VIEW.initialColor ?? 'white');",'')
    page='\n'.join(line.rstrip() for line in page.splitlines())+'\n'
    page=page.replace("name: 'Crane study'","name: 'Sliding crane'")
    page=page.replace("frame: {walls: 'off', doors: 'off', glazing: 'off', roofs: 'off',",
                      "frame: {walls: 'off', doors: 'off', glazing: 'off', roofs: 'off', floors: 'off',")
    return page


def build():
    g=json.loads((SOURCE/'geometry.json').read_text())
    template,view,base=read(TEMPLATE)
    _,_,study=read(SOURCE)
    revise(g,study)
    meshes=assembly(g,study,base)
    page=viewer(template,view,meshes)
    g.update(frame_version=OUT.name,status='Accepted coordinated layout. Structural details preliminary.',
             selection=dict(date='2026-12-11',source=SOURCE.name,scope='Coordinated garage assembly including the B-2 post and continuous BE'))
    g['previous_selection']=g.pop('parent_selection')
    manifest=dict(release=OUT.name,entrypoint='garage-3d.html',geometry='geometry.json',
                  status=g['status'],generator='../../src/garage-openscad/accepted_frame.py',
                  baseline='../20261211.04-accepted-b2-post/garage-3d.html',
                  study='../../studies/'+SOURCE.name+'/README.md')
    OUT.mkdir(exist_ok=True)
    for name,data in [('geometry',g),('manifest',manifest)]:
        (OUT/(name+'.json')).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    (OUT/'garage-3d.html').write_text(page)
    verify()


def verify():
    page,view,meshes=read(OUT)
    g=json.loads((OUT/'geometry.json').read_text())
    prev=json.loads((SOURCE/'geometry.json').read_text())
    _,_,old=read(SOURCE)
    assert not any(s in page for s in ('renderer.clearDepth','render(highlighted','drawPost(','post-overlay',
        'positionJointMarkers','applyColor(', 'id="versions"','id="frames"','id="joint-markers"','data-detail='))
    assert not any(k in view for k in ('prior','postAxis','joints','bases','comparison'))
    assert view['models']==[dict(label='Accepted model',href='garage-3d.html',current=True)]
    assert len(g['members'])==191 and set(meshes)=={n for n,p in old.items() if not p['category'].endswith('-check')}
    for key in ('nodes','links','segments','sections','releases','quads','springs','west_post','utility_layout','crane'):
        assert g[key]==prev[key],key
    for name,member in g['members'].items():
        for key in ('start','end','width','depth'):
            assert member[key]==prev['members'][name][key],name
    for n in ('B-1','B-1A','B-2','BWI','West wall post','BR-N-1','East shed diagonal'):
        assert (meshes[n]['category'],meshes[n]['color'],meshes[n]['opacity'])==('frame',STEEL,1)
    changed=set(brace_ends.POSTS)|set(g['joint_review']['brace_ends'])
    for n,v in meshes.items():
        assert ("id: '"+v['category']+"'") in page,(n,v['category'])
        if n not in changed:
            assert all(v[k]==old[n][k] for k in ('p','i','w')),n
    assert len(brace_ends.check(g,{n:unpack(meshes[n]) for n in g['members'].keys()|changed}))==16
    print('Verified accepted viewer and unchanged axes, 12 supports, sections and layout.',len(meshes),'parts.')


if __name__=='__main__':
    build()
