"""Conservative full-span follow-up. Test one W12×22 weight at all three marks."""
import os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def configure():
    import trial as tr, restraint as r
    size='W12X22'
    # AISC v16 US sheet 2. Keep the first study's mechanical properties intact.
    new=tr.c.sections.Section(size,'W',4.03,12.3,.425,6.48,4.66,156.,.293,
                     3.66,29.3,2.31,25.4,.848,4.91,22.,True,tw=.26)
    tr.SHAPES[size]=new
    tr.s=r.s=new
    tr.CW=r.CW=164.
    r.H=new.d-new.t
    tr.W=tr.t.W=size
    tr.RISE=new.d/2+.5
    tr.TRIALS['flexFull']=tr.replace(tr.TRIALS['flex'],rim='W8X24')
    return tr

if __name__=='__main__':
    tr=configure()
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    if len(sys.argv)>3:
        tr.run(folder,sys.argv[2],sys.argv[3])
    else:
        def task(item):
            k,tag=item
            path=folder/(k+'_'+tag+'.log')
            with path.open('w') as f:
                done=subprocess.run([sys.executable,'uniform.py',str(folder),k,tag],stdout=f,stderr=subprocess.STDOUT,
                             env={**os.environ,'VECLIB_MAXIMUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
            print(k,tag,done.returncode,path.read_text()[-260:],flush=True)
            return done.returncode
        with ThreadPoolExecutor(max_workers=int(os.environ.get('GARAGE_WORKERS','6'))) as pool:
            jobs=[(k,tag) for tag in tr.CASES for k in ('clearance','repeat','flex')]
            jobs.extend(('repeat','deployed-20-'+suffix) for suffix in ('low','bare','lift'))
            if len(sys.argv)==2 or sys.argv[2]=='full':
                jobs2=[('flexFull',tag) for tag in tr.CASES]
                jobs=jobs2 if len(sys.argv)==3 else jobs+jobs2
            assert not any(list(pool.map(task,jobs)))
