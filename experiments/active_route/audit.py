"""Audit predicted vs realised information value on selected starts."""
from pathlib import Path
import sys
import json
import gzip
import numpy as np
from forks import triggers


def audit(src,dst):
    cases, raw = [], {}
    for seed,t,run in triggers(src):
        g = run[t]['gesture']
        w = int(np.argmax(run[t]['blind']))
        case = dict(seed=seed,t=t,forecast=run[t]['full'][g]-run[t]['full'][w])
        for kind in ('walk','erase'):
            key = f'fork-{seed}-{t}-{kind}'
            branch = json.loads((src/(key+'.json')).read_text())
            assert branch[:t] == run[:t]
            raw[key] = branch[t:]
            diff = [x['utility']-y['utility'] for x,y in zip(run[t:t+6],branch[t:t+6])]
            case[kind] = dict(immediate=diff[0], total=sum(diff), length=len(diff),
                              changed=run[t]['follow']!=branch[t]['follow'])
        cases.append(case)
    seeds = sorted({c['seed'] for c in cases})
    rng = np.random.default_rng(413)
    idx = rng.integers(len(seeds),size=(5000,len(seeds)))
    stats = {}
    for field in ('forecast','walk','erase'):
        def outcome(c):
            return c[field] if field=='forecast' else c[field]['total']
        x = np.array([np.mean([outcome(c) for c in cases if c['seed']==s]) for s in seeds])
        stats[field] = [float(x.mean()),*np.quantile(x[idx].mean(1),[.025,.975]).tolist()]
    (dst/'forks.json.gz').write_bytes(gzip.compress(json.dumps(raw).encode(),mtime=0))
    (dst/'audit.json').write_text(json.dumps(dict(stats=stats,cases=cases),indent=2))
    print(stats, len(seeds), len(cases), sum(c['erase']['changed'] for c in cases))


if __name__ == '__main__':
    audit(*map(Path,sys.argv[1:]))
