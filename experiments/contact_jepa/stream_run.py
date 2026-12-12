"""Fresh continuous JEPA starts with the same memory and action predictor."""
import sys
import json
from pathlib import Path
from copy import deepcopy
import torch
from continuous import Bench, Continuous, SEEDS, run

MODES = ('original','adapted','blind')


def attach(model,path,normalize_only=False):
    adapted = deepcopy(model)
    updated = torch.load(path,weights_only=True,map_location='cpu')
    expected = {k for k in model.net.state_dict() if k.startswith(('sensor.','context.','xm','xs'))}
    assert set(updated)==expected
    if normalize_only:
        updated = {k:v for k,v in updated.items() if k in ('xm','xs')}
    adapted.net.load_state_dict({**model.net.state_dict(),**updated})
    return adapted


if __name__ == '__main__':
    _,weights,rl,walk,out,shard,count = sys.argv[:7]
    extra = sys.argv[7:]==["--normalize"]
    weights = Path(weights)
    bench = Bench(Path(rl).resolve(),Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed in SEEDS:
        model = Continuous(weights,seed)
        adapted = attach(model,weights/f'adapter{seed}.pt',extra)
        for i in range(36000+int(shard),36024,int(count)):
            for mode in (('normalized',) if extra else MODES):
                arm = 'blind' if mode=='blind' else 'full'
                rows = run(bench,model,i,arm,friction,schedule_seed=i-5000,
                           adapted=None if mode=='original' else adapted)
                (Path(out)/f'{seed}-{i}-{mode}.json').write_text(json.dumps(rows,allow_nan=False))
