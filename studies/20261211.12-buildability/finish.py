"""Generate the offline comparison and relative release links."""
from pathlib import Path
import csv,json
here=Path(__file__).resolve().parent
out=here.parents[1]/'viz'/here.name
read=lambda f:json.loads((out/f).read_text())
r=read('results.json')
data={'comparison':r['comparison'],'tests':r['tests']}
for opt,p in [('clearance','clearance-'),('repeat','')]:
    with (out/'runs.csv').open() as f:
        r2=next(row for row in csv.DictReader(f) if row['option']==opt and row['run']=='deployed-20-reduced')
    data[opt]=dict(prefix=p,stock=read(p+'stock.json'),fit=read(p+'fit.json'),r2=r2)
u=read('w22/results.json')
data['uniform']=dict(comparison=u['comparison'],tests=u['tests'])
for opt,p in [('clearance','w22/clearance-'),('repeat','w22/')]:
    with (out/'w22/runs.csv').open() as f:
        r2=next(row for row in csv.DictReader(f) if row['option']==opt and row['run']=='deployed-20-reduced')
    data['uniform'][opt]=dict(prefix=p,stock=read(p+'stock.json'),fit=read(p+'fit.json'),r2=r2)
page=(here/'review.html').read_text().replace('/*DATA*/',json.dumps(data,allow_nan=False,separators=(',',':')))
(out/'index.html').write_text(page)
study='../../studies/'+here.name+'/'
doc=dict(release=here.name,entrypoint='index.html',status='Four review trials. Accepted assembly unchanged.',
         viewer='clearance-garage-3d.html',alternate='garage-3d.html',baseline='../20261211.07-accepted-frame/garage-3d.html',
         uniform=['w22/clearance-garage-3d.html','w22/garage-3d.html'],study=study+'README.md',generator=study+'rebuild.py',data=sorted(str(p.relative_to(out)) for p in out.rglob('*')
             if p.suffix in ('.json','.csv') and p.name!='manifest.json'))
(out/'manifest.json').write_text(json.dumps(doc,indent=2)+'\n')
