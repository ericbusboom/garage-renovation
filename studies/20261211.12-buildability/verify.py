"""Read-only release regression. Requires only standard Python and Node."""
import csv, json, re, math, subprocess, itertools
from pathlib import Path
root=Path(__file__).resolve().parent
out=root.parents[1]/'viz'/root.name
def rows(name):
    with (out/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def read(name):return json.loads((out/(name+'.json')).read_text())
manifest=read('manifest')
for path in manifest['data']+[manifest[k] for k in ('entrypoint','viewer','alternate','baseline','study','generator')]:
    assert (out/path).is_file(),path
for page in out.glob('*.html'):
    text=page.read_text()
    for script in re.findall(r'<script>(.*?)</script>',text,re.S):
        subprocess.run(['node','--check'],input=script,text=True,check=True)
    for attr in re.findall(r'\b(?:href|src)="([^"]*)"',text):
        if attr.startswith(('#','https://')) or "'" in attr:continue
        assert (out/attr.split('#')[0]).is_file(),attr
summary=read('results')
for k,n in summary['counts'].items():assert len(rows(k))==n,k
a=summary['comparison']
runs=rows('runs')
assert len(a)==46 and len({(v['option'],v['run']) for v in runs})==len(runs)==119
assert all(float(v['residual'])<.002 and float(v['moment'])<40 and float(v['force'])<.002 for v in runs)
assert all(float(v['mesh'])<.003 and float(v['elastic'])>0 for v in rows('girders'))
assert a['open']['upper']>1.11 and a['minimum']['max_wall']>65
assert a['square']['path']<a['square']['target'] and a['flex']['path']<a['flex']['target']
assert a['repeat']['path']>a['repeat']['target'] and a['pinned']['service']>2.3
index=(out/'index.html').read_text()
dataset=json.loads(index.split('const data=',1)[1].split(', c=data.comparison',1)[0])
assert dataset['comparison']==a
for k,prefix,rim,net in [('repeat','','W8X18',619),('clearance','clearance-','W8X24',175)]:
    g=read(prefix+'geometry')
    fit=read(prefix+'fit')
    stock=read(prefix+'stock')
    assert dataset[k]['fit']==fit and dataset[k]['stock']==stock
    assert abs(sum(float(x['lb']) for x in rows(prefix+'parts'))-fit['hardware_lb'])<1e-5
    assert abs(sum(float(x['saving']) for x in rows('weight') if x['option']==k)-a[k]['saving'])<1e-5
    assert round(a[k]['saving']-fit['hardware_lb'])==net
    assert len(rows(prefix+'contacts'))==501 and max(float(x['gap_in']) for x in rows(prefix+'contacts'))<.001
    assert all(float(x['trial_in3'])<=float(x['original_in3'])+.001001 for x in rows(prefix+'existing'))
    assert fit['tool_probes']==40 and fit['new_steel_overlaps']==0
    assert all(t['stations']==73 for t in fit['side_approach'])
    assert len(g['finite_joints'])==(29 if k=='repeat' else 25)
    for joint in g['finite_joints']:
        x,y=joint['site'],joint['point']
        assert x in g['nodes'] and y in g['nodes']
        assert not any(set(link[:2])=={x,y} for link in g['links'])
    assert all(g['sections'][n]=='W12X19' for n in ('R-W1','BE.upper','B-2'))
    assert all(g['sections'][n]==rim for n in ('CT.top','R-W4','E.top','W.top'))
    assert g['fascia_top_in']==238.25
    assert sum(s=='HSS5X5X3/16' for s in g['sections'].values())==9
    for n in ['Cross W girder','Cross E girder']:
        assert g['sections'][n]=='W8X24' and g['members'][n]['start'][2]==234.285
    ctx=rows(prefix+'scene')
    assert sum(x['change']=='increased' for x in ctx)==fit['increased']
    assert not any(x['part'].startswith('Cross') and 'fasteners' in x['part'] for x in ctx)
    aperture=[x for x in ctx if 'clear aperture' in x['scene']]
    if k=='repeat':
        x,=aperture
        assert x['part']=='R-W4' and abs(float(x['z2'])-float(x['z1'])-.21)<.001
    else:assert not aperture
    for bars in [stock[rim],stock['W12X19']]+[v for label in stock if label.startswith('20')
        for typ in stock[label].values() for v in typ['plan'].values()]:
        for bar in bars:
            assert abs(bar['ft']*12-1.-sum(x+.125 for x in bar['cuts'].values())-bar['spare'])<.001
            assert bar['spare']>=0
    assert [x['ft'] for x in stock[rim]]==[40,40]
    assert len(rows(prefix+'envelope'))==191
    primary=[x for x in runs if x['run'].endswith('-review') and x['option']==k]
    assert len(primary)==4 and max(int(x['flags']) for x in primary)==0
    for test in ('upper','rw','roof','B2_live','W4','u_uniform'):
        assert abs(a[k][test]-max(float(x[test]) for x in primary))<1e-6
    assert a[k]['upper']<1<a[k]['u_uniform'] and a[k]['B2_live']<243.75/360
    actions=rows(prefix+'actions')
    for x in rows(prefix+'stiffness'):
        vals=[v for v in actions if v['point']==x['point']]
        assert len(vals)==68*sum(v['option']==k for v in runs)
        for v in vals:
            for axis in 'xyz':
                for f,d,s in [('F','d','k'),('M','r','kr')]:
                    stiff=float(x[s+axis])
                    assert abs(float(v[f+axis])-float(v[d+axis])*stiff)<1e-5+5.01e-9*stiff
    combos=rows(prefix+'combinations')
    for x in combos:
        peak,ma,mb,mc=[float(x[f]) for f in ('peak_lbin','ma','mb','mc')]
        assert math.isclose(12.5*peak/(2.5*peak+3*ma+4*mb+3*mc),float(x['cb']),abs_tol=1e-6)
    for tag in {x['run'] for x in combos}:
        group=[x for x in combos if x['run']==tag]
        assert len(group)==136 and sum(x['combo'][0]=='C' for x in group)==118
    page=(out/(prefix+'garage-3d.html')).read_text()
    view=json.loads(page.split('const VIEW=',1)[1].split('; const MESHES=',1)[0])
    assert [x['href'] for x in view['models']]==[manifest['baseline']]
    assert page.count('"category":"conflict"')==fit['increased']
    assert all('data-inspect="'+cam+'"' in page for cam in ('south','cler','rail','glass','skin','full'))
    assert ('data-inspect="opening"' in page)==(k=='repeat')
    print(k,net,'lb saving,',fit['contacts'],'contacts,',fit['increased'],'increased scene intersections')
print('119 runs, 46 settings, both complete viewer releases and comparison verified')
