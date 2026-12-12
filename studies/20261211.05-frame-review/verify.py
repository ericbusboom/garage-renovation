"""Run after release.py. Check published numbers, connectivity, loads and fit."""
from pathlib import Path
import csv
import json
import numpy as np

HERE = Path(__file__).resolve().parent
VIZ = HERE.parents[1]/'viz'
OUT = VIZ/HERE.name
rows = {p.stem:json.loads(p.read_text()) for p in HERE.glob('*second*.json')}
runs = [r for k,r in rows.items() if k.endswith('-review')]
assert len(runs)==4
selected=json.loads((VIZ/'assembly-models.json').read_text())[0]
assert selected['id']=='accepted'
assert (VIZ/'latest/garage-3d.html').samefile(VIZ/selected['page'])
assert not (VIZ/'latest').samefile(OUT)
assert len(rows)==19
assert {r['name'] for r in rows.values() if not r['equilibrium_ok']} == {
    'deployed-second-storage','deployed-second-without','deployed-second-shed',
    'stowed-soft-second-shed','deployed-second-west'}
for row in runs:
    assert not row['flags'] and not row['gaps']
    assert row['peak_residual_lb'] < .2 and max(row['dcr'].values())<1
    assert abs(row['loads']['L100']['fy']+41901.9)<.2
    assert abs(row['loads']['WX+.pi']['fy']-8949.1)<.2
    assert abs(row['seismic']['seismic_weight_lb'] + row['loads']['D']['fy'])<.2
    for span in row['spans'].values():
        assert max(span['rise_in'],span['sag_in']) < span['limit_in']
    with np.load(HERE/(row['name']+'.npz')) as a:
        d = json.loads(str(a['info']))
        assert len(d['cases'])==27 and len(d['bases'])==12
        for e,v in zip(d['ends'],a['actions']):
            if e['released'][4:]==[True,True]:
                assert np.max(np.abs(v[:,4:]))<.05
        assert all(len(d['bases'][b])==len(d['cases']) for b in d['bases'])
for m,sag in {'B-1A':.656,'B-2':.514,'B-1':.546,'BWI south':.235}.items():
    assert round(max(r['spans'][m]['sag_in'] for r in runs),3)==sag
assert round(max(r['spans']['B-1A']['absolute_down_in'] for r in runs),3)==.898
assert round(max(r['post_max_lb'] for r in runs))==26559
assert round(max(r['service_lb'] for r in runs))==17172
ref = rows['deployed-second-review']
assert abs(rows['deployed-second-fine']['dcr']['BR-N-2']-ref['dcr']['BR-N-2']) < .0001
for name in ('storage','without','review'):
    assert rows['deployed-second-'+name+'-linear']['peak_residual_lb']<.001
assert abs(rows['deployed-second-storage-linear']['seismic']['seismic_weight_lb']
           - ref['seismic']['seismic_weight_lb'] - .25*41901.9)<.2
east = [r['shed_reactions_lb']['EF@-63.base'] for k,r in rows.items() if k.endswith('-east')]
assert len(east)==4 and round(min(min(x.values()) for x in east))==-1519
gravity = [v for x in east for k,v in x.items() if k.startswith('C2')]
assert round(min(gravity))==787 and round(max(gravity))==841
with (HERE/'support-actions.csv').open() as f:
    base = list(csv.DictReader(f))
assert len(base)==12*27*4
for station, peak in [('EF@-63.base',-5599),('W4.base',-7868)]:
    assert round(min(float(r['up_lb']) for r in base if r['base']==station))==peak
g = json.loads((OUT/'geometry.json').read_text())
r = g['joint_review']
assert len(g['members'])==190 and len(r['joints'])==7 and len(r['seats'])==108
assert len(r['other_intersections_in3'])==17 and len(r['wall_intersections_in3'])==47
mass = .28356*sum(v for k,v in r['volumes_in3'].items() if k not in g['members'])
assert 169<mass<170
for k in r['seats']:
    assert r['volumes_in3'][k]*.28356<1.14
for j in r['joints']:
    assert sum(r['volumes_in3'][j[k]] for k in ('tab','bolt_set'))*.28356<3.45
print('Verified 4 principal cases, 15 comparisons, 12 bases, 7 beam ends and 108 joist seats.')
