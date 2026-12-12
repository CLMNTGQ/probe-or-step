"""Exploratory live interpolation runs for all fits."""
from pathlib import Path
import sys
import json
import numpy as np
from evaluate import ci,pack,unpack
from network import SEEDS


def summary(data):
    gains, added, avoided = [], [], []
    for seed in SEEDS:
        runs = data[str(seed)]
        def col(arm,field):
            return np.array([[r[field] for r in run] for run in runs[arm]])
        for arm in ('full','blind'):
            np.testing.assert_array_equal(col(arm,'gesture'),col(arm,arm).argmax(-1))
        g = col('full','gesture')
        b = col('full','blind').argmax(-1)
        added.append(int(((g%2==1)&(b%2==0)).sum()))
        avoided.append(int(((g%2==0)&(b%2==1)).sum()))
        gains.append((col('full','utility')-col('blind','utility')).mean(1))
    return dict(gain=ci(np.mean(gains,axis=0)),extra=added,avoided=avoided,
                per_fit=[float(v.mean()) for v in gains])


if __name__ == '__main__':
    src,out = map(Path,sys.argv[1:])
    first = unpack(out/'routes.json.gz')['records']
    runs = {'11':{k:first['smooth_'+k] for k in ('full','blind')}}
    for seed in (29,47):
        runs[str(seed)] = {k:[json.loads((src/f'{i}-smooth{seed}-{k}.json').read_text())
                             for i in range(32000,32024)] for k in ('full','blind')}
    pack(out,'extra-smooth.json.gz',{k:runs[k] for k in ('29','47')})
    stats = summary(runs)
    (out/'sensitivity.json').write_text(json.dumps(stats,indent=2))
    print(stats)
