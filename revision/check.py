"""Run from repository root with Python -I. Read-only, no fresh trajectories."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k,v in a.items():
            compare(v,b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for u,v in zip(a,b):
            compare(u,v)
    elif isinstance(a,float):
        np.testing.assert_allclose(a,b,rtol=1e-8,atol=1e-10)
    else:
        assert a==b

if not __debug__:
    raise RuntimeError("Run without -O")
folder=Path('revision')
with (folder/'claims.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==len({r['id'] for r in rows})==308
for r in rows:
    assert r['verified']==('yes' if r['evidence'] in {'R','T','D'} else 'no')
    for p in r['source_file'].split(' | '):
        assert Path(p).is_file(),p
for p,sha in json.loads((folder/'inputs.json').read_text()).items():
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha,p
expected=json.loads((folder/'evidence.json').read_text())
for name,target in expected.items():
    data=json.loads(subprocess.check_output([sys.executable,'-I',str(folder/(name+'.py'))]))
    compare(data,target)
    print(name,'matches phase 1 snapshot')
print('Ledger and input checks passed. This does not validate unavailable raw episodes.')
