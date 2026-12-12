from pathlib import Path
import sys
import gzip
import json
import numpy as np
from report import ci, SEEDS

src, dst = map(Path,sys.argv[1:])
records = {arm:[json.loads((src/f'{i}-smooth_{arm}.json').read_text()) for i in SEEDS]
           for arm in ('full','blind')}
def extract(arm,key):
    return np.array([[x[key] for x in run] for run in records[arm]])
g = extract('full','gesture')
b = extract('full','blind').argmax(-1)
for arm in records:
    np.testing.assert_array_equal(extract(arm,arm).argmax(-1),extract(arm,'gesture'))
summary = dict(added=int(((g%2==1)&(b%2==0)).sum()), avoided=int(((g%2==0)&(b%2==1)).sum()),
               gain=ci(extract('full','utility')-extract('blind','utility')),
               utilities={k:ci(extract(k,'utility')) for k in records})
print(summary)
(dst/'smooth.json').write_text(json.dumps(summary,indent=2))
(dst/'smooth.json.gz').write_bytes(gzip.compress(json.dumps(records).encode(),mtime=0))
