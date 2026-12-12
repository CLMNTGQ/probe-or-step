"""One intervention per replay. All later decisions use the latent full model."""
import json
from pathlib import Path
import sys
import numpy as np
from route import Bench, mission
from latent import Latent


def triggers(directory):
    for seed in range(31000,31024):
        run = json.loads((directory/f'{seed}-latent_full.json').read_text())
        for t, row in enumerate(run):
            if row['gesture']%2 and np.argmax(row['blind'])%2==0:
                yield seed,t,run


if __name__ == '__main__':
    _, fit, rl, walk, src, shard, count = sys.argv
    model = Latent(Path(fit),11)
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed,t,run in list(triggers(Path(src)))[int(shard)::int(count)]:
        for kind in ('walk','erase'):
            branch = mission(bench,model,seed,'full',friction,(t,kind))
            assert branch[:t] == run[:t]
            assert branch[t]['prior'] == run[t]['prior']
            if kind=='erase':
                assert branch[t]['gesture']==run[t]['gesture'] and branch[t]['signal']==run[t]['signal']
                assert branch[t]['belief']==run[t]['prior']
            else:
                assert branch[t]['gesture']%2==0
            (Path(src)/f'fork-{seed}-{t}-{kind}.json').write_text(json.dumps(branch))
