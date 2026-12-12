"""Independent solver processes, one load matrix per job. No shared edits."""
import sys,os,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from trial import CASES,TRIALS
folder=Path(sys.argv[1])
folder.mkdir(exist_ok=True,parents=True)
args=sys.argv[2:]
options=[k for k in args if k in TRIALS]
cases=[k for k in args if k not in TRIALS] or CASES
assert options and all('-' in k for k in cases)
def solve(job):
    opt,tag=job
    out=folder/(opt+'_'+tag+'.log')
    with out.open('w') as f:
        res=subprocess.run([sys.executable,'trial.py',str(folder),opt,tag],stdout=f,stderr=subprocess.STDOUT,
                           env={**os.environ,'VECLIB_MAXIMUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
    print(opt,tag,res.returncode,out.read_text()[-210:],flush=True)
    return res.returncode
with ThreadPoolExecutor(max_workers=int(os.environ.get('GARAGE_WORKERS','7'))) as pool:
    codes=list(pool.map(solve,[(opt,tag) for tag in cases for opt in options]))
assert not any(codes)
