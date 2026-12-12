"""Audit the retained comparison, CAD, viewer, solver checks and load traces."""
from pathlib import Path
import csv
import json
import re
import subprocess
from collections import Counter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
V=ROOT/'viz'/HERE.name
U,R='BE.upper','R-W1'
def read(name):
    return json.loads((V/name).read_text())

def rows(name):
    with (V/name).open() as f:
        result=list(csv.DictReader(f))
    assert all(None not in r and None not in r.values() for r in result)
    return result

manifest=read('manifest.json')
for link in [*manifest['data'],*(manifest[k] for k in ['viewer','alternate','entrypoint','generator','study','baseline'])]:
    assert (V/link).is_file(),link
old=read('../20261211.07-accepted-frame/geometry.json')
data=read('results.json')
o=data['options']
runs=rows('checks.csv')
assert len(runs)==len({(r['option'],r['run']) for r in runs})==160
assert Counter(r['option'] for r in runs)=={n:5 for n in o}
assert min(float(r['factor']) for r in runs)>1
for key,limit in [('residual',.001),('force_lb',.001),('moment_lbin',30)]:
    assert max(float(r[key]) for r in runs)<limit
for name,m in o.items():
    subset=[r for r in runs if r['option']==name and r['run'].endswith('review')]
    assert len(subset)==4
    for key in (R,U,'BE','B-2','N2','E.top'):
        assert abs(max(float(r[key+'_ratio']) for r in subset)-m['members'][key])<1e-7
    for key,field in [(R,'rw_section'),(U,'section'),('BE','outer_section')]:
        assert all(r[field]==m['schedule'][key] for r in subset)
    if name.startswith(('match','simple','ring','all','web')):
        s='W12X'+name[-2:]
        assert m['schedule'][R]==m['schedule'][U]==s
        assert m['schedule']['BE']==(s if name.startswith(('ring','all')) else 'W14X22')
        assert m['schedule']['B-2']==('W12X16' if name=='all16' else 'W12X19')
        assert set(m['restraint'])=={R,U,'BE'}
assert o['match19']['restraint'][U][1]<.40<1<o['match19']['members'][U]
assert o['simple19']['members'][R]>o['match19']['members'][R]>.65
assert o['all16']['members']['BE']>1 and o['all16']['sag']['B-2'][0]>243.75/360
assert o['all19']['delta']>o['ring19']['delta']+450
assert o['ring19']['restraint']['BE'][1]>1
assert o['web19']['members'][U]<.5
assert o['w13']['members'][U]>1>o['w15']['members'][U]
assert o['tube8']['ranges']['w_post_up'][1]<0
assert o['omit8']['ranges']['c_post_up'][0]<0<o['omit8']['ranges']['c_post_up'][1]
assert o['pair']['chords']['BE.lower'][0]>1.18
assert all(.83<d['w_etop_down']/d['w_loft_up']<.86 for d in o['tie']['changes'].values())
assert len(data['fit']['outer']['W12X19']['lost_contacts_in'])==15
forces=rows('forces.csv')
assert len([r for r in forces if r['combo']=='C2 minus C2 without L100'])==160
q={r['combo']:float(r['w_loft_up']) for r in forces if r['option']=='suspend8' and r['run']=='stowed-5-review'}
assert round(q['S2 D+L'])==2343 and round(q['S3 D+Lr'])==-1670
ends=rows('local-ends.csv')
assert all(count==59 for count in Counter((r['option'],r['run'],r['member']) for r in ends).values())
pins=[r for r in ends if r['member']==R and r['option']=='simple19']
assert len(pins)==295 and max(abs(float(r[e+'_'+m])) for r in pins for m in ('My','Mz') for e in 'ij')<.01
supports=rows('supports.csv')
assert len(supports)==13*5*12*68
assert all(c==12 for c in Counter((r['option'],r['run'],r['combo']) for r in supports).values())
for k,count in [('match19',443),('tube8',455),('omit8',453),('w15',443)]:
    prefix='' if k=='tube8' else k+'/'
    g=read(prefix+'geometry.json')
    m=rows(prefix+'members.csv')
    assert len(g['members'])==len(m)==(190 if k=='omit8' else 191)
    assert g['sections']=={r['member']:r['section'] for r in m}
    for r in m:
        if r['member'] in o[k]['members']:
            assert abs(float(r['ratio'])-o[k]['members'][r['member']])<.00001
    rv=g['joint_review']
    report=rv['east_transfer']
    assert not report['frame_hits_in3'] and report['contacts']==len(rv['contacts'])==count
    assert len(rv['seat_updates'])==29 and g['members']['B-2']['top_in']==118.5
    assert g['sections']['BE']=='W14X22' and 'guides' not in g
    assert ('E.W3' in g['fascia_supports'])==(k!='omit8')
    for name in ('E.clerestory','E.W3'):
        if name in g['members']:assert g['members'][name]['start'][2]>150
    for name in (U,R):
        for side in ('start','end'):
            def top(a):
                v=a['members'][name]
                return v[side][2]+v['depth']/2
            assert abs(top(g)-top(old))<1e-6
    for name,pt in g['nodes'].items():
        assert all(pt[v]==old['nodes'][name][v] for v in 'xy')
    assert all(a in g['nodes'] and b in g['nodes'] and a!=b for _,a,b in g['segments'])
    if k=='match19':
        assert g['members'][R]['end']==g['members'][U]['start']
        assert len(report['shoe_gaps_in'])==5 and max(report['shoe_gaps_in'].values())<.001
        assert set(g['nodes']['BE.small@2.5']['members'])=={R,U,'S3'}
        assert report['rafter_end_allowance_in']==.035
    assert 'renderer.clearDepth' not in (V/prefix/'garage-3d.html').read_text()
for page in V.rglob('*.html'):
    text=page.read_text()
    for link in re.findall(r'href="([^"]+)"',text):
        if not link.startswith(('http','#')):assert (page.parent/link.split('#')[0]).exists(),link
    for script in re.findall(r'<script[^>]*>(.*?)</script>',text,re.S):
        if script.strip():subprocess.run(['node','--check'],input=script,text=True,check=True)
assert (V/'results.json').read_text().strip() in (V/'index.html').read_text()
print('Verified',len(o),'options,',len(runs),'runs,',len(forces),'force rows,',len(ends),'end pairs,',len(supports),'reaction vectors and 4 full scenes.')
