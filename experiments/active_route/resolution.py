"""Re-score the same live priors under finer planning grids."""
import json
import gzip
import sys
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from route import grid, World
from latent import Latent


def rescore(model, runs, n):
    model.grid = grid(n)
    model.tree = cKDTree(model.grid)
    model.cache = {b:model.solve(b) for b in (False,True)}
    flags = []
    for t in range(16):
        priors = np.array([run[t]['prior'] for run in runs])
        actions = []
        for b in (False,True):
            q = model.q(t,model.branches(priors,b),model.cache[b][5,t+1])
            actions.append(q.argmax(1))
            if n==12:
                np.testing.assert_allclose(q,[run[t]['blind' if b else 'full'] for run in runs])
        flags.extend([[int(i)+31000,t] for i in np.flatnonzero((actions[0]%2==1)&(actions[1]%2==0))])
    return flags


if __name__ == '__main__':
    fit, dst = map(Path,sys.argv[1:])
    records = json.loads(gzip.decompress((dst/'routes.json.gz').read_bytes()))['records']
    results = {}
    for key, model in [('full',World(fit)), ('latent_full',Latent(fit,11))]:
        results[key] = {n:rescore(model,records[key],n) for n in (12,24,36)}
    (dst/'resolution.json').write_text(json.dumps(results))
    print(results)
