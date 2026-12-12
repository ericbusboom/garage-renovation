"""Export the W12×22 trial with uniform moment used for 3D colors."""
from uniform import configure
from pathlib import Path
import runpy,sys
tr=configure()
tr.OUT=tr.OUT/'w22'
from shop_report import generate
if __name__=='__main__':
    generate(Path(sys.argv[1]))
    runpy.run_path(str(tr.HERE/'publish.py'),run_name='__main__')
