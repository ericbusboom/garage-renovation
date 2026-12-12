"""Freeze the selected full-opening W12×19 mesh, working points and analysis colors."""
from pathlib import Path
import csv,json,re,subprocess

ROOT=Path(__file__).resolve().parents[2]
VIZ=ROOT/'viz'
SOURCE=VIZ/'20261211.12-buildability'
OLD=VIZ/'20261211.07-accepted-frame'
OUT=VIZ/'20261212.01-accepted-w12'
MARKS=('BE.upper','R-W1','B-2')
CAMERAS={'W4':'W4.base','W3':'W3.base','J097':'West post.base','N1':'N1.base','N2':'N2.base',
         'E-N2':'EF@268.base','E-S2':'EF@-63.base','E-S3':'EF@-6.base','S1':'S1.base','SW0':'SW0.base',
         'DOOR-W':'DOOR-W.base','Hinge':'Shed hinge base'}

def encode(obj):return json.dumps(obj,separators=(',',':'),allow_nan=False).replace('</','<\\/')
def put(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
def extract(page):
    head,rest=page.split('const VIEW=',1)
    v,rest=rest.split('; const MESHES=',1)
    m,tail=rest.split(';</script>',1)
    return head,json.loads(v),json.loads(m),tail
def generate():
    OUT.mkdir(exist_ok=True)
    g=json.loads((SOURCE/'clearance-geometry.json').read_text())
    old=json.loads((OLD/'geometry.json').read_text())
    head,v,m,tail=extract((SOURCE/'clearance-garage-3d.html').read_text())
    status='Accepted layout. Member, joint and foundation engineering remains preliminary.'
    g.update(status=status,frame_version=OUT.name,selection=dict(date='2026-12-12',source=SOURCE.name,
          option='clearance',scope='Full opening, W12×19 at R-W1, BE.upper and B-2, W8×24 perimeter, split HSS walls and corresponding connections'),
          previous_selection=old['selection'],spring_basis='Finite link assumptions in finite_joints. Foundation sizing and stiffness unresolved.')
    g.pop('source_selection')
    g['west_post']['section_status']='Selected layout, engineering pending'
    review=g['joint_review']
    review['fit_screen']=review.pop('trial')
    g['support_locations']=CAMERAS
    v.update(title='Garage renovation',sub='Accepted assembly · December 12, 2026',
       dims='W12×19 upper pair and B-2 · W8×24 roof perimeter. Joint restraint and foundations need engineering review.',
       initialPreset='assembly',initialColor='white',initialCamera='iso',
       models=[dict(label='Accepted model',href='garage-3d.html',current=True)])
    with (SOURCE/'clearance-envelope.csv').open() as f:results={r['member']:r for r in csv.DictReader(f)}
    assert set(results)==set(g['members'])==set(old['members']) and len(results)==191
    for name,x in results.items():
        p=m[name]
        assert p['category']=='frame' and p['member']['section']==g['sections'][name]==x['section']
        assert p['member']['dcr']==float(x['ratio']) and p['member']['run']==x['run']
        assert all(t in p['colors'] for t in ('governing','utilisation','connection'))
        assert p['color']=='#f4f4f1' and p['opacity']==1
        p['colors']['schedule']=p['colors'].pop('trial')
    for name in MARKS:assert g['sections'][name]=='W12X19'
    for name in (*g['fascia'],'Cross W girder','Cross E girder'):
        assert g['sections'][name]=='W8X24' and g['members'][name]['start'][2]==234.285
    assert sum(s=='HSS5X5X3/16' for s in g['sections'].values())==9
    assert g['north_doors']==old['north_doors'] and g['crane']==old['crane']
    assert len(g['finite_joints'])==25 and len(review['contacts'])==501
    assert set(CAMERAS.values())=={k for k,x in g['nodes'].items() if x['support']}
    assert all(all(x[q]==old['nodes'][k][q] for q in 'xyz') for k,x in g['nodes'].items() if x['support'])
    assert sum(x['category']=='frame' for x in m.values())==412
    assert sum(x['category']=='crane' for x in m.values())==24
    for name,part in m.items():
        if part['category']=='frame' and name not in results:
            part['color']='#576675' if name.endswith(('fasteners','bolts')) else '#b1bfc7'
        if part['category']=='conflict':assert ' ∩ ' in name
    assert all(k in m and (m[k]['category']=='frame' or k=='Loft floor') for pair in review['contacts'] for k in pair)
    # Preserve normals, true depth, toggles, picking and the steel itself.
    page=head+'__MODEL__;</script>'+tail
    def change(a,b):
        nonlocal page
        assert page.count(a)==1,a
        page=page.replace(a,b)
    change('Full opening · Joint review','Garage · Accepted W12 frame')
    change('src/garage-openscad/accepted_frame.py','src/garage-openscad/accepted_w12.py')
    change('../'+OLD.name+'/garage-3d.html','garage-3d.html')
    change('href="index.html">Compare weights and joints ↗','href="footings.html">Footings and post loads ↗')
    change('value="trial">Proposed changes','value="schedule">W12 and post layout')
    change("if (mode === 'trial')","if (mode === 'schedule')")
    change('Study cameras','Connection views')
    change('Increased overlaps with scene','Unresolved building and storage overlaps')
    change('W12×19 trial ·','W12×19 ·')
    change('Trial seat and two rib pairs','Seat and two rib pairs')
    change('Separate trial · Choose S3 joint or E.clerestory for details','Accepted frame · Choose a joint or click a member')
    change('Full opening trial ·','Accepted assembly ·')
    change('W12 upper pair uses Cb and assumed restraint.', 'BE.upper uses the bending gradient and assumed restraint. Uniform moment gives 129%.')
    change('    else if (!tag) inspect(\'full\');','')
    # No intrusion by the selected W8×24. Remove the alternate opening camera.
    page=re.sub(r"      opening: \[75,266,230,[^\n]+\n",'',page).replace("'skin','opening'","'skin'")
    change('    const views = {',"""    const views = {
      ...VIEW.baseCameras,""")
    change("    if (['glass','skin','rail'", "    if (Object.hasOwn(VIEW.baseCameras,tag)) inspect(tag);\n    else if (['glass','skin','rail'")
    change('<button class="btn" data-inspect="full">','<button class="btn" data-inspect="base-J097">B-2 base</button><button class="btn" data-inspect="base-W4">W4 base</button><button class="btn" data-inspect="full">')
    change('      readout.innerHTML = `<b>${label}</b>${detail}<br>',"""      const base=VIEW.postBase[h.object.userData.label];
      const support=base ? ' · <a href="footings.html#'+base+'">Post loads ↗</a>' : '';
      readout.innerHTML = `<b>${label}</b>${detail}${support}<br>""")
    v['baseCameras']={}
    v['postBase']={}
    for label,k in CAMERAS.items():
        node=g['nodes'][k]
        post,=[n for n in node['members'] if not n.startswith(('BR-','East shed'))]
        v['postBase'][post]=label
        x,y=node['x'],node['y']
        caption=post if label==post else label+' · '+post
        v['baseCameras']['base-'+label]=[x,y,19,136,-.9 if x<100 else .9,1 if y>100 else -1,.44,
          f'{caption} at floor datum. Below-grade dimensions unknown.']
    # Place the full mesh payload only after the template transformations.
    page=page.replace('__MODEL__','const VIEW='+encode(v)+'; const MESHES='+encode(m))
    assert 'Proposed changes' not in page and 'Separate trial' not in page
    (OUT/'garage-3d.html').write_text(page)
    put('geometry.json',g)
    put('manifest.json',dict(release=OUT.name,entrypoint='garage-3d.html',geometry='geometry.json',status=status,
        generator='../../src/garage-openscad/accepted_w12.py',baseline='../'+OLD.name+'/garage-3d.html',
        source='../'+SOURCE.name+'/clearance-garage-3d.html',study='../../studies/'+SOURCE.name+'/README.md',
        foundations='footings.html',loads='foundation-loads.csv',foundation_study='../../studies/20261212.02-foundations/README.md',
        foundation_generator='../../studies/20261212.02-foundations/build.py'))
    _,_,stored,_=extract((OUT/'garage-3d.html').read_text())
    original=extract((SOURCE/'clearance-garage-3d.html').read_text())[2]
    assert set(original)==set(stored) and all(stored[n][q]==item[q] for n,item in original.items() for q in ('p','i','w','category'))
    subprocess.run(['node','--check'],input='\n'.join(re.findall('<script>(.*?)</script>',page,re.S)),text=True,check=True)
    print('Verified',len(stored),'objects, 191 member checks, 501 contacts, 12 unchanged bases, W8×24 opening and crane')
if __name__=='__main__':generate()
