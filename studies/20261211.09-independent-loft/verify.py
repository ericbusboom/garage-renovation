"""Check the generated files without needing the scratch solver directory."""
import csv
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'viz'/HERE.name
accepted=(ROOT/'viz/20261211.07-accepted-frame')
g=json.loads((OUT/'geometry.json').read_text())
old=json.loads((accepted/'geometry.json').read_text())
data=json.loads((OUT/'results.json').read_text())
o=data['options']
assert len(data['cases'])==8 and all(len(rows)==68 for rows in data['cases'].values())
assert len(o)==18 and o['guide']['changes']=={'B-2':'W12X19'}
assert g['sections']=={**old['sections'],'B-2':'W12X19'}
for k,v in old['nodes'].items():
    assert all(v[axis]==g['nodes'][k][axis] for axis in 'xyz')
assert set(g['nodes'])-set(old['nodes'])=={'E.W3.pin','E.clerestory.pin'}
assert g['members']['B-2']['top_in']==118.5
assert len(g['joint_review']['seat_updates'])==29
assert g['joint_review']['other_intersections_in3']==old['joint_review']['other_intersections_in3']
assert len(g['joint_review']['contacts'])==439
for k in g['guides']:
    v=g['joint_review']['guide_fit'][k]
    assert v['orientations']==544 and v['peak_overlap_in3']<.001
    assert len(v['old_fork_hits'])==(0 if k=='E.W3' else 8)
    assert o['guide']['feet'][k]['pull']==0
assert o['originalSize']['sag']['B-2']['live']>243.75/360
assert all(r['live']<243.75/360 and r['total']<243.75/240 for r in o['guide']['sag'].values())
assert o['common']['members']['BE']>1 and o['w12']['members']['R-W1']>1
assert o['guide']['brace'][0]<.60 and o['guide']['brace'][-1]>2.49
assert o['both19']['brace'][1]>1.23
assert 823<o['light']['saved']<824
assert 5837<o['short']['feet']['E.W3']['pull']<5838
assert 8371<o['locked']['feet']['E.W3']['pull']<8373
assert 0.7634<o['guide']['feet']['E.W3']['travel']<.7635
assert o['guide']['feet']['E.clerestory']['bearing']==205
assert o['fitted']['feet']['E.W3']['pull']==o['offset']['feet']['E.W3']['pull']==0
assert .998<o['offset']['feet']['E.W3']['travel']<1
for name,count in [('members',191),('checks',91),('guide-forces',4896),('support-forces',13056)]:
    with (OUT/(name+'.csv')).open() as f:
        rows=list(csv.DictReader(f))
        assert len(rows)==count and all(None not in r and None not in r.values() for r in rows)
        if name=='members':
            for r in rows:
                k=r['member']
                assert r['section']==g['sections'][k]
                if k in o['guide']['members']:assert abs(float(r['ratio'])-o['guide']['members'][k])<.00001
        if name=='checks':
            assert min(float(r['min_factor']) for r in rows)>1
            assert max(float(r['eq']) for r in rows)<.001
            assert len(set((r['option'],r['run']) for r in rows))==count
        if name=='guide-forces':
            for r in rows:
                if r['option']!='guide':continue
                q=data['cases'][r['run']][r['combo']][int(r['post']=='E.clerestory')]
                assert r['state']==q[0] and abs(max(0,float(r['opening_in']))-q[1])<1e-6
for name in ('garage-3d.html','index.html'):
    text=(OUT/name).read_text()
    assert '/*DATA*/' not in text
    for link in re.findall(r'href="([^"]+)"',text):
        if not link.startswith(('http','#')):assert (OUT/link.split('#')[0]).exists(),link
    for script in re.findall(r'<script[^>]*>(.*?)</script>',text,re.S):
        if script.strip():subprocess.run(['node','--check'],input=script,text=True,check=True)
assert (OUT/'results.json').read_text().strip() in text
for entry in json.loads((OUT/'manifest.json').read_text())['data']:
    assert (OUT/entry).is_file()
print('Verified trial work points, CAD contacts, movements, 91 solves, forces, links and scripts.')
