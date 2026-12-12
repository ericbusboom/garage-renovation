"""Publish the selected coordinated assembly through the regular garage viewer."""
from base64 import b64decode
from collections import Counter
import csv
from itertools import combinations
import json

import manifold3d as mf
import numpy as np
import trimesh

import build as cad
from accepted_crane_view import load_family, utilisation_color
from accepted_utilities import PAYLOAD,ROOT
import brace_ends

VIZ=ROOT/'viz'
TEMPLATE=VIZ/'20261210.05-accepted-utility-layout'
SOURCE=VIZ/'20261211.06-coordinated-frame'
OUT=VIZ/'20261211.07-accepted-frame'
STEEL='#f4f4f1'
DETAILS={'tabs','seats','gussets','east-gussets','fasteners','shoes'}
CRANE_ROLES={'trolleys':4,'guide-bodies':4,'keepers':4,'wedges':2,
             'tubes':3,'rear-tie':1,'nose-hoist':1,'forces':5}
PRIMARY={f'{state}-{deck}-review' for state in ('stowed','deployed') for deck in (5,20)}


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


def member_colors(g,view):
    """Use the same four-run envelope as the coordinated frame report."""
    with (SOURCE/'members.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(g['members']) and {r['member'] for r in rows}==set(g['members'])
    # Frame designation is intentional. A rigid end alone does not make a moment frame.
    released=Counter(key.rsplit('#',1)[0] for key,ends in g['releases'].items()
                     for end in ends if all(end[4:]))
    registry=cad.moment_frames
    result={}
    for row in rows:
        name=row['member']
        assert row['section']==g['sections'][name] and row['run'] in PRIMARY,name
        dcr=float(row['ratio'])
        assert np.isfinite(dcr) and dcr>=0,name
        family=load_family(row['case'])
        if name in registry.MOMENT_MEMBERS:
            kind='moment'
        elif name in registry.BRACED_MEMBERS or name==brace_ends.EAST:
            kind='braced'
        elif name in registry.EXPLICIT_SIMPLE_MEMBERS or released[name]>=2:
            kind='simple'
        else:
            kind='unassigned'
        state,deck,_=row['run'].split('-')
        combo=f"{family.title()} · {row['case']} · {state} · {deck} kip/in deck"
        member=dict(section=row['section'],classification=kind,dcr=dcr,combo=combo,
                    family=family,run=row['run'],basis=row['basis'],mode=row['mode'])
        colors=dict(utilisation=utilisation_color(dcr,view['utilisation']),
                    governing=view['governing'][family],connection=view['connection'][kind])
        result[name]=dict(member=member,colors=colors)
    return result


def assembly(g,study,view):
    # All solver members belong to the building. Study colors and visibility
    # overrides must not follow the roof, runway girders or opening steel.
    results=member_colors(g,view)
    meshes={}
    for name,item in study.items():
        group=item['category']
        if group.endswith('-check') or group=='old-head':
            continue
        if name in g['members']:
            item.update(category='frame',color=STEEL,opacity=1,**results[name])
        elif group in DETAILS:
            item.update(category='frame',color='#646d76' if group=='fasteners' else '#c8cdd0',opacity=1)
        elif group in CRANE_ROLES:
            item.update(category='crane',craneRole=group)
        elif group=='opening':
            # The outline marks the clear opening, not a physical steel member.
            item.update(category='clearances')
        meshes[name]=item
    return meshes


def viewer(template,view,meshes):
    # Start before the post trials. There is only one render of the structure.
    view.update(title='Garage renovation',sub='Accepted assembly · December 11, 2026',
                dims='Coordinated framing. Connection and foundation details are preliminary.',
                hasResults=True,initialColor='white',initialPreset='assembly',
                models=[dict(label='Accepted model',href='garage-3d.html',current=True)])
    def encode(obj):
        return json.dumps(obj,separators=(',',':')).replace('</','<\\/')
    page=PAYLOAD.sub('/* accepted assembly */</script>',template)
    def block(start,finish,replacement=''):
        nonlocal page
        a=page.index(start)
        page=page[:a]+replacement+page[page.index(finish,a):]
    def change(old,new):
        nonlocal page
        assert page.count(old)==1,old
        page=page.replace(old,new)
    block('    <section class="joint-info"', '    <div class="shortcuts">')
    block('  const frameItem = ITEMS.find(', '  const presetButtons =')
    change('Built by src/garage-openscad/build.py', 'Built by src/garage-openscad/accepted_frame.py')
    change('.ctl label {', '.shortcuts > .ctl:first-child { grid-template-columns: auto minmax(0, 1fr); }\n.ctl label {')
    # Use one crane switch outside the building presets. The slider changes
    # the position of the sliding subassembly, never the parked guides.
    block("    {id: 'crane', name: 'Crane study'", "    {id: 'building', name: 'Building'")
    change('    <div id="groups"></div>',"""    <div class="shortcuts">
      <div class="row" data-row="crane">
        <span class="sw" style="background:#c44f31"></span><span class="name">Sliding crane</span>
        <span class="seg" role="group" aria-label="Sliding crane" id="crane-mode">
          <button type="button" data-mode="on">On</button><button type="button" data-mode="off">Off</button>
        </span>
      </div>
      <div class="ctl" id="crane-travel">
        <label for="carriage">Travel</label>
        <div class="inline"><input type="range" id="carriage" min="0" max="42" value="0">
          <output class="val" id="carriageVal" for="carriage">Stowed</output></div>
      </div>
      <label class="check" id="load-arrows" hidden>
        <input type="checkbox" id="parked"> Show 2,000 lb load arrows
      </label>
    </div>
    <div id="groups"></div>""")
    change('>Sliding-tube crane</button>','>Deploy crane</button>')
    change("label: 'Roofs', note: 'Solar, cap, lean-to and skylight'",
           "label: 'Roof surfaces', note: 'Panels, soffit and skylight'")
    change("note: 'Machine operator space'","note: 'Operator space and north opening'")
    change("  const ITEMS = GROUPS.flatMap(g => g.items);","""  const crane = {id: 'crane', move: -.32};
  const presetItems = GROUPS.flatMap(g => g.items);
  const ITEMS = [crane, ...presetItems];""")
    change('ITEMS.every(it => it.mode', 'presetItems.every(it => it.mode')
    change('ITEMS.forEach(it => { it.mode = PRESETS', 'presetItems.forEach(it => { it.mode = PRESETS')
    change('colors: data.colors};', 'colors: data.colors, role: data.craneRole};')
    block('    const parkedOnly =', '      p.mat.opacity = ghost', """    it.group.visible = on;
    const extended = $('carriage').value === $('carriage').max;
    if (it === crane) {
      $('crane-travel').hidden = !on;
      $('load-arrows').hidden = !on || !extended;
    }
    it.parts.forEach(p => {
      const visible = on && (p.role !== 'wedges' || extended)
        && (p.role !== 'forces' || (extended && $('parked').checked));
      p.mesh.visible = visible;
""")
    change('p.cap.visible = on &&', 'p.cap.visible = visible &&')
    change('p.edges.visible = edgesOn;', 'p.edges.visible = visible && edgesOn;')
    change('meshList.filter(m => m.userData.item.group.visible)', 'meshList.filter(m => m.visible)')
    block('  function moveTubes()', "  $('carriage').addEventListener", """  $('crane-mode').querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
    crane.mode = b.dataset.mode;
    applyItem(crane);
    clearPts();
  }));
  function moveTubes() {
    const travel = +$('carriage').value, max = +$('carriage').max;
    if (travel !== max) $('parked').checked = false;
    $('carriageVal').value = travel === 0 ? 'Stowed' : travel === max ? 'Deployed' : travel + ' in';
    for (const p of crane.parts) {
      if (!moving.has(p.role)) continue;
      for (const obj of [p.mesh, p.back, p.front, p.edges]) obj.position.y = (travel - max) * 25.4;
    }
    applyItem(crane);
    clearPts();
  }
""")
    change("    $('carriage').value = $('carriage').max;", """    crane.mode = 'on';
    $('carriage').value = $('carriage').max;""")
    change("    $('carriage').value = 0;", """    crane.mode = crane.def;
    $('carriage').value = 0;""")
    # Only change the material colors of analyzed members. Hardware and equipment
    # retain their own materials. No extra render pass or study controls.
    block("    ['frame', 'runways'", '      part.mat.color.set(', """    ITEMS.find(it => it.id === 'frame').parts.forEach(part => {
      if (!part.colors) return;
""")
    # Keep the displayed palette stable when the cursor moves over the structure.
    change('hover === it ? 0x1c1408', "hover === it && it.id !== 'frame' ? 0x1c1408")
    change('    marks.clear(); queueDraw();',"""    if (marks.children.length) {
      readout.textContent = measuring ? 'Click the first point.' : 'Click a part to inspect it.';
    }
    marks.clear(); queueDraw();""")
    block('      const result = member?.dcr', '      readout.innerHTML = `<b>', """      const detail = member ? ` · ${escapeText(member.section)}
        <br><b>${(member.dcr * 100).toFixed(1)}%</b> · ${escapeText(member.combo)}
        <br><span class="hint">${escapeText(member.mode)} · ${escapeText(member.basis)}
        · ${COLOR_LABELS.connection[member.classification]}</span>` : '';
""")
    block("    queueDraw();\n  }\n  if (!VIEW.hasResults)", "  $('color').addEventListener",
          """    if (mode === 'utilisation' || mode === 'governing') {
      legend.innerHTML += '<div style="margin-top:6px">Peak across four runs · crane stowed or deployed, deck stiffness 5 or 20 kip/in. Roof trusses are preliminary. Click a member for its check.</div>';
    }
    queueDraw();
  }
""")
    change('      positionJointMarkers();','')
    change('    <div class="joint-markers" id="joint-markers" aria-hidden="true"></div>','')
    change("frame: {walls: 'off', doors: 'off', glazing: 'off', roofs: 'off',",
           "frame: {walls: 'off', doors: 'off', glazing: 'off', roofs: 'off', floors: 'off',")
    page='\n'.join(line.rstrip() for line in page.splitlines())+'\n'
    change('/* accepted assembly */',
           f'const MESH_Q={cad.MESH_QUANTUM}; const VIEW={encode(view)}; const MESHES={encode(meshes)};')
    return page


def build():
    g=json.loads((SOURCE/'geometry.json').read_text())
    template,view,_=read(TEMPLATE)
    _,_,study=read(SOURCE)
    revise(g,study)
    meshes=assembly(g,study,view)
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
        'positionJointMarkers','id="versions"','id="frames"','id="joint-markers"','data-detail='))
    assert view['hasResults'] and view['initialColor']=='white' and page.count('id="color"')==1
    assert 'function applyColor(mode)' in page and 'Peak across four runs' in page
    assert all(f'<option value="{mode}">' in page for mode in ('white','utilisation','governing','connection'))
    assert {k for k,p in meshes.items() if 'colors' in p}==set(g['members'])
    assert {s[0] for s in g['steel']} <= g['members'].keys()
    assert page.count('data-row="crane"')==1 and 'id="crane-mode"' in page
    assert not any("id: '"+group+"'" in page for group in (*CRANE_ROLES,'old-head','runways','kingposts','opening'))
    crane={n:p['craneRole'] for n,p in meshes.items() if p['category']=='crane'}
    assert Counter(crane.values())==CRANE_ROLES
    assert crane=={n:p['category'] for n,p in old.items() if p['category'] in CRANE_ROLES}
    assert all(meshes[n]['category']=='frame' for n in
               (*g['crane']['continuous_roof_kingposts'],*g['crane']['geometry']['stations']))
    # Check the embedded ratios and governing cases against the raw runs, independent of the CSV.
    runs={run:json.loads((ROOT/'studies'/SOURCE.name/'cases'/(run+'.json')).read_text()) for run in PRIMARY}
    assert all(r['frame_version']==SOURCE.name and set(r['members'])==set(g['members']) for r in runs.values())
    for name in g['members']:
        assert (meshes[name]['category'],meshes[name]['color'],meshes[name]['opacity'])==('frame',STEEL,1),name
        member,colors=meshes[name]['member'],meshes[name]['colors']
        peak,run=max((r['members'][name]['dcr'],k) for k,r in runs.items())
        check=runs[run]['members'][name]
        case=check['combo']
        assert member['dcr']==round(peak,5) and member['run']==run and case in member['combo'],name
        assert all(member[k]==check[k] for k in ('basis','mode','section')),name
        assert colors['utilisation']==utilisation_color(round(peak,5),view['utilisation'])
        assert colors['governing']==view['governing'][load_family(case)]
        assert colors['connection']==view['connection'][member['classification']]
    assert {meshes[n]['member']['classification'] for n in ('BWI','B-1A','B-2')}=={'simple'}
    print('Verified all member colors and governing cases against the four primary runs.')
    assert not any(k in view for k in ('prior','postAxis','joints','bases','comparison'))
    assert view['models']==[dict(label='Accepted model',href='garage-3d.html',current=True)]
    assert len(g['members'])==191 and set(meshes)=={n for n,p in old.items()
        if not p['category'].endswith('-check') and p['category']!='old-head'}
    for key in ('nodes','links','segments','sections','releases','quads','springs','west_post','utility_layout','crane'):
        assert g[key]==prev[key],key
    for name,member in g['members'].items():
        for key in ('start','end','width','depth'):
            assert member[key]==prev['members'][name][key],name
    changed=set(brace_ends.POSTS)|set(g['joint_review']['brace_ends'])
    for n,v in meshes.items():
        assert ("id: '"+v['category']+"'") in page,(n,v['category'])
        if n not in changed:
            assert all(v[k]==old[n][k] for k in ('p','i','w')),n
    assert len(brace_ends.check(g,{n:unpack(meshes[n]) for n in g['members'].keys()|changed}))==16
    print('Verified accepted viewer and unchanged axes, 12 supports, sections and layout.',len(meshes),'parts.')


if __name__=='__main__':
    build()
