"""Run against packaged geometry and HTML, independently of the fit builder."""
import csv
import re
from physical import SOURCE,OUT,ROOT,prior,solid,NEW,json,np
from handoff import RUNS,PRIMARY,MAIN,maximum,action_table
from itertools import combinations

VIZ=ROOT/'viz'
selected=json.loads((VIZ/'assembly-models.json').read_text())[0]
assert selected['id']=='accepted'
assert (VIZ/'latest/garage-3d.html').samefile(VIZ/selected['page'])
assert not (VIZ/'latest').samefile(OUT)
def read(base):
    payload=prior.PAYLOAD.search((base/'garage-3d.html').read_text())
    return (json.loads((base/'geometry.json').read_text()),json.loads(payload.group(3)),json.loads(payload.group(2)))

a,b,c=read(SOURCE)
g,m,v=read(OUT)
review=g['joint_review']
assert set(g['members'])-set(a['members'])=={NEW} and len(g['members'])==191
assert set(g['sections'])==set(g['members'])
assert {k for k in a['sections'] if a['sections'][k]!=g['sections'][k]}=={'BR-N-1','E.slope'}
assert len(review['seats'])==108 and len(review['joints'])==14
assert len(review['contacts'])==431
for k,p in a['members'].items():
    for side in ('start','end'):
        q=g['members'][k][side]
        assert abs(q[0]-p[side][0])<.0002,k
        if p['family']!='wood':
            assert q[1]==p[side][1] and (q[2]==p[side][2] or (k=='West wall post' and q[2]==106)),k
for k,o in b.items():
    if k not in g['members'] and k!='Loft floor':assert m[k]==o,k
assert v['models']==[dict(label='Accepted model',href='../latest/garage-3d.html')]
assert all(b[k]==p for k,p in v['prior'].items())
assert all(k in v['prior'] for k in b if m[k]['p']!=b[k]['p'])
assert len(g['springs'])==20 and len(g['segments'])==488
assert len(g['links'])==73 and len(g['quads'])==12
assert len(g['nodes'])==388 and len(v['bases'])==12
for n,h in v['bases'].items():
    assert np.allclose(h['position'],[a['nodes'][n][t] for t in 'xyz'])
    assert g['nodes'][n]['support']
assert 'BE shed web splice' not in g['nodes']
assert len(solid(m['BE']).decompose())==1
assert [len(solid(m[k]).decompose()) for k in ('B-1A','B-2','BWI')]==[2,2,1]
objs={k:solid(m[k]) for k in set(g['members'])|set(review['volumes_in3'])}
for k,n in review['contacts']:
    assert objs[k].min_gap(objs[n],1)<.001,(k,n)
pairs=[]
for i,j in combinations(sorted(objs),2):
    t=(objs[i]^objs[j]).volume()
    if t>.001:
        assert not {i,j}.intersection(review['volumes_in3'])
        assert b[i]==m[i] and b[j]==m[j]
        pairs.append([i,j,round(t,4)])
assert pairs==review['other_intersections_in3'] and len(pairs)==236
glass=solid(m['Glazing'])
for n in review['volumes_in3']:
    if n=='Loft floor': continue
    old=solid(b[n]) if n in b else prior.M()
    if n=='W.slope saddle':old=solid(b['W.slope'])+solid(b['W1'])
    assert ((glass^objs[n])-old).volume()<=.001,n
assert len(RUNS)==15 and len(PRIMARY)==4
for r in RUNS.values():
    assert len(r['audit'])==68 and r['stable']
    assert max(s['max_eq_residual'] for s in r['audit'].values())<.001
    assert max(s['force_lb'] for s in r['resultant_checks'].values())<.001
    assert max(s['moment_lbin'] for s in r['resultant_checks'].values())<30
    assert all(s['elastic_factor']>1 for s in r['audit'].values() if s['elastic_factor'])
    assert not r['deflection_violations']
    assert r['frame_version']==OUT.name
row=PRIMARY['deployed-20-review']
fine=RUNS['deployed-20-fine']
assert all(abs(t['dcr']-fine['members'][k]['dcr'])<1e-5 for k,t in row['members'].items())
assert round(maximum(row,0)[0],3)==.414
assert round(maximum(RUNS['deployed-20-bare'],0)[0],3)==1.383
assert round(RUNS['deployed-20-reduced']['members']['BR-W-2']['dcr'],3)==.979
assert max(r['span']['B-2']['sag_in'] for r in PRIMARY.values())<.509
for k in PRIMARY:
    assert RUNS[k]['seismic']['base_shear_lb']==13390.1
    assert set(RUNS[k]['members'])==set(g['members'])
for file,count in [('members',191),('base-actions',3264),('joint-actions',5229),('panel-actions',80),('stations',388)]:
    assert len(list(csv.DictReader((OUT/(file+'.csv')).open())))==count
for target in re.findall('href="([^"]+)"',(OUT/'results.html').read_text()):
    if not target.startswith('https://'):
        assert (OUT/target.partition('#')[0]).is_file(),target
print('Verified fixed layout, before/after geometry, contacts, intersections, actions, 15 runs and links.')
