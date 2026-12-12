"""Check report numbers, signed forces, case pairing, and accepted post contacts."""
import csv
from math import isclose
from subprocess import run
from results import OUT, CASES, SCHEDULE, CHANGES, ROOT, json, BASE, C2
from accepted_frame import read,unpack
import numpy as np

def verify():
    result=json.loads((OUT/'results.json').read_text())
    page=(OUT/'index.html').read_text()
    js=page.split('<script>')[1].split('</script>')[0]
    run(['node','--check'],input=js,text=True,check=True)
    client=json.loads(js.split('const DATA=')[1].split(';\nconst el=')[0])
    assert client['paths']==result['paths']
    assert len(client['options'])==23
    for k,t in client['options'].items():
        for member in {*CHANGES[k],'B-1','B-2','R-W1','E.top','W.top','N-M','N2','Hip NW bottom chord 01'}:
            assert t['members'][member]==result['options'][k]['members'][member]
    for name,count in [('checks',105),('members',23*191),('post-forces',4*59*7)]:
        with (OUT/(name+'.csv')).open() as f:
            rows=list(csv.DictReader(f))
            assert len(rows)==count and all(None not in row for row in rows)
    assert result['statistics']['E.W3']['max']<0
    assert result['statistics']['E.clerestory']['tension']==149
    for k in ('accepted','deployed'):
        trace=result['paths'][k]
        case=CASES[0 if k=='accepted' else 2]
        a=np.load(BASE/'cases'/(case+'.npz'))
        info=json.loads(str(a['info']))
        actions=a['actions']
        for n in ('E.top','W.top'):
            for tag in ('gravity','roofHeavy','withWind'):
                j=info['cases'].index(trace['labels'][tag])
                ref=sorted(actions[i,j,5]/12000 for i,e in enumerate(info['ends']) if e['member']==n)
                assert np.allclose(ref,sorted(f['moment_kft'] for f in trace['rows'][tag][n]),atol=1e-6)
        assert abs(trace['rows']['gravity']['vertical_lb']-trace['rows']['noLoft']['vertical_lb']
                   -1.6*trace['rows']['loft']['vertical_lb'])<.01
    for k,expect in [('accepted',32.98),('hinge',33.38),('free3',12.38),('freeBoth',6.79)]:
        r=result['paths'][k]['rows']['gravity']
        assert isclose(max(abs(v['moment_kft']) for v in r['E.top']),expect,abs_tol=.005)
    assert result['options']['head']['stress'][2]>1 and result['options']['split']['members']['N2'][1]>.69
    assert result['options']['all18']['members']['E.top'][1]>1
    assert 795<result['options']['fixedRails']['lb']<796
    release=ROOT/'viz/20261211.07-accepted-frame'
    g=json.loads((release/'geometry.json').read_text())
    assert g['sections']==SCHEDULE
    mesh=read(release)[2]
    for post,lo,hi in [('E.clerestory','B-1','E.top'),('E.W3','B-2','E.top'),
                       ('W2','BW','W.top'),('N-M','B-N','R-W4'),('N2','B-N','E.top')]:
        obj=unpack(mesh[post])
        for part in (lo,hi):
            assert obj.min_gap(unpack(mesh[part]),1)<.001
    assert g['members']['W3']['start'][2]==0 and g['members']['E.W3']['start'][2]==112.5
    print('Verified diagnostics, signed end actions, report data, CAD contacts and script syntax.')

if __name__=='__main__':
    verify()
