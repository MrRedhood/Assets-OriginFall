"""Public CI uses synthetic requests only. No game repository access."""
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from generate import make
from kits import KINDS
from validate import validate

root=Path('catalog-smoke').resolve()
os.environ.update(PREVIEW_SIZE='256',PREVIEW_SAMPLES='4')
for i,k in enumerate(sorted(KINDS)):
    folder=root/k
    folder.mkdir(parents=True)
    make(i,0,folder,[],dict(id=f'TST-{i:06d}',digest=k,family=k,name='High-capacity'))
    validate(folder,1)
