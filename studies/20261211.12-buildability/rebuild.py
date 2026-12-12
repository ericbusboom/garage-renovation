"""Rebuild in isolated child processes, including the OpenSCAD frame runs."""
from pathlib import Path
import sys, os, subprocess
from shop_report import FULL,SHORT,EXTRA,PRIMARY,R2
root=Path(__file__).resolve().parent
scratch=Path(sys.argv[1]).resolve()
def run(*args):
    subprocess.run([sys.executable,*args],cwd=root,check=True,
          env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONHASHSEED':'0'})
run('batch.py',scratch,*SHORT,PRIMARY[0],R2)
run('batch.py',scratch,*FULL)
run('batch.py',scratch,'repeat',*EXTRA)
run('shop_report.py',scratch)
run('publish.py')
run('uniform.py',scratch/'uniform')
run('uniform_report.py',scratch/'uniform')
run('finish.py')
run('verify.py')
