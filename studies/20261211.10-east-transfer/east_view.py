"""Full accepted scene with the east transfer trial at true depth."""
import csv
from transfer import *
from east_fit import assembly
import accepted_frame as accepted

def viewer(runs,n):
    t=TESTS[n]
    assert n in ('tube8','omit8','match19','w15')
    match=n=='match19'
    wide=n in ('match19','w15')
    nested=n!='tube8'
    omit=t.mode=='omit'
    dest=OUT/n if nested else OUT
    dest.mkdir(exist_ok=True)
    g,mesh,view,page,fit=assembly(t.size,omit,match)
    with (dest/'members.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('member section basis run case mode ratio gross_lb warnings'.split())
        for name in sorted(g['members']):
            d,k=max((runs[tag]['members'][name]['dcr'],tag) for tag in PRIMARY)
            v=runs[k]['members'][name]
            assert v['section']==g['sections'][name]
            w.writerow([name,v['section'],v['basis'],k,v['combo'],v['mode'],round(d,5),
                        round(v['weight'],2),' / '.join(v['flags'])])
    with patch.object(accepted,'SOURCE',dest):
        colors=accepted.member_colors(g,view)
    for name,item in colors.items():
        mesh[name].update(item)
        mesh[name]['colors']['trial']={
            'B-2':'#2360ab','B-1':'#2360ab','E.W3':'#d96729','E.clerestory':'#d96729',
            'N2':'#367277','S3':'#367277','E.top':'#538899','BE':'#806298',U:'#008364',
            'B-S':'#50949c'}.get(name,'#d6dbdf')
    if match:mesh[RW]['colors']['trial']='#008364'
    for post in P:
        if post not in mesh:continue
        mesh[post]['member']['classification']='simple'
        mesh[post]['colors']['connection']=view['connection']['simple']
    view.update(title='Trial without E.W3' if omit else 'East transfer study',sub='Continuous BE.upper · December 11, 2026',
                dims='BE.upper is hollow steel, 8 in tall × 3 in wide with ¼ in nominal walls. Gold marks interfaces still to detail.',
                models=[dict(label='Accepted model',href=('../../' if nested else '../')+ACCEPTED.name+'/garage-3d.html')],
                initialColor='trial',initialPreset='frame')
    if wide:
        view['title']='Matching W12×19' if match else 'W8×15 trial'
        view['dims']=('R-W1, BE.upper and B-2 use W12×19. BE.upper exceeds the unbraced check. Verify lateral restraint.' if match else
                      'BE.upper uses W8×15. Check girder restraint, fit and connections.')
    page=accepted.PAYLOAD.sub('/* data here */</script>',page)

    def change(a,b):
        nonlocal page
        assert page.count(a)==1,a
        page=page.replace(a,b)
    change('>Guide detail</button>','>Crane guides</button>')
    change('<title>Garage renovation</title>','<title>East transfer · Full garage trial</title>')
    change('<div class="dims" id="dims"></div>','''<div class="dims" id="dims"></div>
      <a class="link" href="index.html">Compare the load paths ↗</a>''')
    change('          <option value="white">','''          <option value="trial">East frame</option>
          <option value="white">''')
    change('      <div id="color-legend"', '''      <div class="presets" aria-label="Study cameras">
        <button class="btn" data-inspect="east">East frame</button>
        <button class="btn" data-inspect="post">E.W3</button>
        <button class="btn" data-inspect="cler">E.clerestory</button>
        <button class="btn" data-inspect="south">S3 base</button>
        <button class="btn" data-inspect="north">N2 end</button>
        <button class="btn" data-inspect="full">Whole frame</button>
      </div>
      <div id="color-legend"''')
    change("    if (mode === 'utilisation') {","""    if (mode === 'trial') {
      legend.innerHTML = '<b style="color:#008364">Green</b> · BE.upper · HSS 8×3×¼<br><b style="color:#c85520">Orange</b> · Short upper posts<br><b style="color:#2360ab">Blue</b> · B-1 and B-2<br><b style="color:#806298">Purple</b> · Outboard BE<br><b style="color:#367277">Teal</b> · S3, B-S, N2 and E.top';
    } else if (mode === 'utilisation') {""")
    change('  // ---------- picking and measuring ----------',"""  function inspect(key) {
    const views = {
      east: [211.5,135,126,565, 1,-.22,.16, 'East side · S3 to N2 · BE sits 36 in outboard'],
      post: [211.5,185,151,151, .96,.38,.32, 'E.W3 ends on BE.upper · No post to B-2'],
      cler: [211.5,71,151,151, 1,-.35,.32, 'E.clerestory ends on BE.upper · No post to B-1'],
      south: [211.5,2.5,127,180, .78,-1,.35, 'S3 starts at B-S · E-S3 is 36 in farther east'],
      north: [211.5,268,151,142, .86,-.78,.30, 'N2 continues to grade · BE.upper ends here']
    };
    applyPreset('frame');
    for (const item of ITEMS) if (item.id==='cabinets' || item===crane) item.mode='off';
    cutAxis='none'; $('cut').value=cutAxis;
    explode=0; $('explode').value=0; $('explodeVal').textContent='0 mm';
    applyCut(); syncPresets(); clearPts();
    if (key==='full') {
      setView('iso'); readout.textContent='Full trial · Select East frame for the transfer girder'; return;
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
    readout.textContent='East transfer trial · Click a part for its check.';
  }));
  // ---------- picking and measuring ----------""")
    change("  applyColor(VIEW.initialColor ?? 'white'); applyCut(); setView(VIEW.initialCamera ?? 'iso');",
           """  applyColor(VIEW.initialColor ?? 'white'); applyCut(); setView(VIEW.initialCamera ?? 'iso');
  function address(){
    const tag=location.hash.slice(1);
    if (['east','south','post','cler','north','full'].includes(tag)) inspect(tag);
    else if (!tag) inspect('full');
  }
  window.addEventListener('hashchange',address); address();""")
    if nested:
        change('href="index.html"',f'href="../index.html#{n}"')
    if match:
        change('Green</b> · BE.upper · HSS 8×3×¼','Green</b> · R-W1 and BE.upper · W12×19')
        change('Blue</b> · B-1 and B-2','Blue</b> · B-1 W12×16 and B-2 W12×19')
        change('East transfer · Full garage trial','Matching W12×19 · Roof corner study')
        change('<button class="btn" data-inspect="east">','<button class="btn" data-inspect="corner">Both W12s</button><button class="btn" data-inspect="rw">R-W1</button><button class="btn" data-inspect="east">')
        change("      east: [211.5", """      corner: [90,124,127,620, .91,-1.12,.54, 'W12×19 trial · R-W1 and BE.upper meet at S3'],
      rw: [91,2.5,145,356, .17,-1,.28, 'R-W1 · Five roof shoes · S3 at right'],
      east: [211.5""")
        change("if (['east','south'","if (['corner','rw','east','south'")
        change("else if (!tag) inspect('full')","else if (!tag) inspect('corner')")
    elif n=='w15':
        change('Green</b> · BE.upper · HSS 8×3×¼','Green</b> · BE.upper · W8×15')
        change('East transfer · Full garage trial','W8×15 · East transfer study')
    if omit:
        change('>E.W3</button>','>Open bay</button>')
        change('E.W3 ends on BE.upper · No post to B-2','Open bay · E.W3 omitted above and below BE.upper')
        change('Orange</b> · Short upper posts','Orange</b> · Short clerestory post')
        change('East transfer · Full garage trial','East transfer · Trial without E.W3')
    change('../../viz/20261207.02-openscad-garage/garage-3d.html',('../../' if nested else '../')+ACCEPTED.name+'/garage-3d.html')
    enc=lambda x:json.dumps(x,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    change('/* data here */',f'const MESH_Q={accepted.cad.MESH_QUANTUM}; const VIEW={enc(view)}; const MESHES={enc(mesh)};')
    (dest/'garage-3d.html').write_text(page)
    (dest/'geometry.json').write_text(json.dumps(g,indent=1,allow_nan=False)+'\n')
    _,view,shown=accepted.read(dest)
    assert len(shown)==len(accepted.read(ACCEPTED)[2])+(2 if wide else 12 if omit else 14)
    for name in g['members']:
        assert shown[name]['member']['dcr']==round(max(runs[k]['members'][name]['dcr'] for k in PRIMARY),5)
    assert not any(w in page for w in ('renderer.clearDepth','render(highlighted','post-overlay'))
    print('Checked',len(g['members']),'trial colors and sections.')
    return fit
