"""Exploratory controls: frozen target and interpolation on matched priors."""
from pathlib import Path
import sys
import json
import numpy as np
from controller import ContactWorld
from evaluate import ci, pack, unpack
from network import SEEDS


def rescore(world,runs):
    flags = set()
    for t in range(16):
        priors = np.array([run[t]['prior'] for run in runs])
        decisions = []
        for b in (False,True):
            q = world.q(t,world.branches(priors,b),world.cache[b][5,t+1])
            decisions.append(q.argmax(1))
        flags.update((int(i),t) for i in np.flatnonzero((decisions[0]%2==1)&(decisions[1]%2==0)))
    return flags


def controls(weights,out,banks):
    records = unpack(out/'routes.json.gz')['records']
    def scores(runs):
        return np.array([[r['utility'] for r in run] for run in runs]).mean(1)
    diffs, fixed, counts = [], [], {}
    for seed in SEEDS:
        runs = records[f'jepa{seed}_full']
        original = {(i,t) for i,run in enumerate(runs) for t,row in enumerate(run)
                    if row['gesture']%2==1 and np.argmax(row['blind'])%2==0}
        smooth = rescore(ContactWorld(weights/f'jepa{seed}.pt',smooth=True),runs)
        counts[str(seed)] = dict(extra=len(original),smooth=len(smooth),shared=len(original & smooth))
        fixed.append(scores(banks[str(seed)]))
        diffs.append(scores(runs)-fixed[-1])
    return dict(counts=counts,fixed=ci(np.mean(fixed,0)),jepa_minus_fixed=ci(np.mean(diffs,0)),
                fit_differences=[float(x.mean()) for x in diffs])


if __name__ == '__main__':
    src, weights, out = map(Path,sys.argv[1:])
    banks = {str(s):[json.loads((src/f'{i}-fixed{s}-full.json').read_text())
                     for i in range(32000,32024)] for s in SEEDS}
    pack(out,'fixed.json.gz',banks)
    data = controls(weights,out,banks)
    print(data)
    (out/'controls.json').write_text(json.dumps(data,indent=2))
