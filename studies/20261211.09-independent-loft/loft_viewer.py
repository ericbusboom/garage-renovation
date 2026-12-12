"""Standalone, full-assembly study viewer. Use the regular frame render and depth test."""
import csv
from unittest.mock import patch
from loft import *
from loft_fit import build
from motion import motion
import accepted_frame as accepted

def export_members(runs):
    with (OUT/'members.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('member section basis run case mode ratio gross_lb warnings'.split())
        for name in sorted(SCHEDULE):
            best,tag=max((runs[k]['members'][name]['dcr'],k) for k in PRIMARY)
            v=runs[tag]['members'][name]
            assert v['section']==B2.get(name,SCHEDULE[name])
            gross=v['weight']
            if name in FEET:
                gross*=(230.32-PIN)/v['length']
            w.writerow([name,v['section'],v['basis'],tag,v['combo'],v['mode'],round(best,5),
                        round(gross,2),' / '.join(v['flags'])])

def viewer(folder):
    OUT.mkdir(exist_ok=True)
    runs={k:json.loads((folder/f'guide-{k}.json').read_text()) for k in CASES['guide']}
    export_members(runs)
    g,mesh,view,page,changed,objs,old=build()
    motion(g,objs,runs)
    with patch.object(accepted,'SOURCE',OUT):
        colors=accepted.member_colors(g,view)
    for name,item in colors.items():
        mesh[name].update(item)
        mesh[name]['colors']['trial']={
            'B-2':'#1063a2','B-1':'#397c9f','E.W3':'#d85b25','E.clerestory':'#d85b25',
            'N2':'#008478','E.top':'#008478','BWI':'#476478',
        }.get(name,'#d5dadd')
    for post in FEET:
        mesh[post]['member']['classification']='guided'
        mesh[post]['colors']['connection']='#0c8580'
    view['connection']['guided']='#0c8580'
    g['springs']=runs[PRIMARY[-1]]['springs']
    g['spring_basis']='Trial deployed 20 kip/in, unsigned envelope.'
    g['joint_review']['source_analysis']=HERE.name
    view.update(title='Independent loft',sub='B-2 and east post study · December 11, 2026',
                dims='Trial fit only. Select a joint to inspect it.',
                models=[dict(label='Accepted model',href='../'+ACCEPTED.name+'/garage-3d.html')],
                initialColor='trial',initialPreset='frame')
    page=accepted.PAYLOAD.sub('/* data here */</script>',page)
    def change(a,b):
        nonlocal page
        assert page.count(a)==1,a
        page=page.replace(a,b)
    change('<title>Garage renovation</title>','<title>Independent loft · Full garage trial</title>')
    change('<div class="dims" id="dims"></div>','''<div class="dims" id="dims"></div>
      <a class="link" href="index.html">Load tests &amp; fit report ↗</a>''')
    change('          <option value="white">','''          <option value="trial">Loft changes</option>
          <option value="white">''')
    change('      <div id="color-legend"', '''      <div class="presets" aria-label="Study cameras">
        <button class="btn" data-inspect="b2">B-2 run</button>
        <button class="btn" data-inspect="cross">J097</button>
        <button class="btn" data-inspect="post">E.W3</button>
        <button class="btn" data-inspect="cler">E.clerestory</button>
        <button class="btn" data-inspect="slot">Slot section</button>
        <button class="btn" data-inspect="full">Whole frame</button>
      </div>
      <div id="color-legend"''')
    change("unassigned: 'Unassigned'","unassigned: 'Unassigned', guided: 'Guided post foot'")
    change('const cap = new THREE.Mesh(capGeometry, capMat);',"""const cap = new THREE.Mesh(capGeometry, capMat);
      if (/^E\\.(W3|clerestory) (carriage|slide base|spherical race|pin|fork)$/.test(name)) {
        cap.material = capMat.clone();
        cap.material.color.copy(mat.color);
      }""")
    change("    if (mode === 'utilisation') {","""    if (mode === 'trial') {
      legend.innerHTML = '<b style="color:#1063a2">Blue</b> · B-2 W12×19 and B-1 W12×16<br><b style="color:#c85520">Orange</b> · Guided posts<br><b style="color:#008478">Teal</b> · N2 and E.top';
    } else if (mode === 'utilisation') {""")
    change('  // ---------- picking and measuring ----------',"""  function inspect(key) {
    const views = {
      b2: [105,185,114,392, .38,-1.5,.86, 'B-2 · W12×19 · Fixed floor elevation'],
      cross: [3.75,185,111,62, 1,-1,-.60, 'J097 · Continuous BWI, interrupted B-2, cap and ribs'],
      post: [211.5,185,121,30, .85,-1.6,.32, 'E.W3 · Guided foot on B-2 with a spherical bearing'],
      cler: [211.5,71,121,30, .85,-1.6,.32, 'E.clerestory · Guided foot on B-1'],
      slot: [211.5,185,121.3,18, .12,-1,.05, 'E.W3 · Gold carriage at lower stop · 1 in travel above']
    };
    applyPreset('frame');
    for (const item of ITEMS) if (item.id==='cabinets' || item===crane) item.mode='off';
    cutAxis = key==='slot' ? 'y' : 'none';
    cutPos=(185-.18)*25.4; cutFlip=false; $('cut').value=cutAxis;
    explode=0; $('explode').value=0; $('explodeVal').textContent='0 mm';
    applyCut(); syncPresets(); clearPts();
    if (key==='full') {
      setView('iso'); readout.textContent='Independent loft trial · Full structure'; return;
    }
    const [x,y,z,r,a,b,c,label]=views[key];
    controls.target.set(x*25.4,y*25.4,z*25.4);
    const d=new THREE.Vector3(a,b,c).normalize();
    camera.position.copy(controls.target).addScaledVector(d,r*25.4/Math.min(1,Math.max(.35,camera.aspect)));
    controls.update(); readout.textContent=label; queueDraw();
  }
  document.querySelectorAll('[data-inspect]').forEach(b => b.addEventListener('click', () => inspect(b.dataset.inspect)));
  presetButtons.forEach(b=>b.addEventListener('click',()=>{
    cutAxis='none'; $('cut').value='none'; applyCut(); setView('iso');
    readout.textContent='Independent loft trial · Click a part for its check.';
  }));
  // ---------- picking and measuring ----------""")
    change("  applyColor(VIEW.initialColor ?? 'white'); applyCut(); setView(VIEW.initialCamera ?? 'iso');",
           """  applyColor(VIEW.initialColor ?? 'white'); applyCut(); setView(VIEW.initialCamera ?? 'iso');
  function address(){
    const tag=location.hash.slice(1);
    if (['b2','cross','post','cler','slot','full'].includes(tag)) inspect(tag);
    else if (!tag) inspect('full');
  }
  window.addEventListener('hashchange',address); address();""")
    enc=lambda x:json.dumps(x,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    change('/* data here */',f'const MESH_Q={accepted.cad.MESH_QUANTUM}; const VIEW={enc(view)}; const MESHES={enc(mesh)};')
    (OUT/'garage-3d.html').write_text(page)
    (OUT/'geometry.json').write_text(json.dumps(g,indent=1,allow_nan=False)+'\n')
    _,view,shown=accepted.read(OUT)
    assert len(shown)==len(accepted.read(ACCEPTED)[2])+10
    for n in SCHEDULE:
        assert shown[n]['member']['dcr']==round(max(runs[k]['members'][n]['dcr'] for k in PRIMARY),5)
    assert not any(w in page for w in ('renderer.clearDepth','render(highlighted','post-overlay'))
    print('Checked all 191 trial colors, sections and force ratios.')

if __name__=='__main__':
    viewer(Path(sys.argv[1]))
