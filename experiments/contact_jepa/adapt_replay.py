"""Exploratory erasure on every additional roll in the adapted JEPA controller."""
from pathlib import Path
import sys
import json
import numpy as np
from continuous import Bench, Continuous, run, SEEDS
from stream_run import attach
from evaluate import pack,unpack


def selected(runs):
    for fit in SEEDS:
        for i,base in enumerate(runs[str(fit)]['adapted']):
            for t,r in enumerate(base):
                if r['gesture']%2==1 and np.argmax(r['scores']['blind'])%2==0:
                    yield fit,36000+i,t,base


def summarize(episodes,branches):
    rows = []
    for fit,i,t,base in selected(episodes):
        rb = branches[f'{fit}-{i}-{t}']
        assert len(rb)==min(16-t,6)
        assert rb[0]['belief']==base[t]['prior'] and rb[0]['gesture']==base[t]['gesture']
        diff = [a['utility']-b['utility'] for a,b in zip(base[t:],rb)]
        first = next((j for j,(a,b) in enumerate(zip(base[t:],rb))
                      if (a['gesture'],a['follow'])!=(b['gesture'],b['follow'])),None)
        rows.append(dict(seed=i,fit=fit,t=t,gain=sum(diff),first=first))
    seeds = sorted({r['seed'] for r in rows})
    gains = np.array([np.mean([r['gain'] for r in rows if r['seed']==s]) for s in seeds])
    idx = np.random.default_rng(815).integers(len(gains),size=(5000,len(gains)))
    return dict(events=len(rows),starts=len(seeds),gain=float(gains.mean()),
                ci95=np.quantile(gains[idx].mean(1),[.025,.975]).tolist(),
                immediate=sum(r['first']==0 for r in rows),
                later=sum(r['first'] is not None and r['first']>0 for r in rows),rows=rows)


if __name__ == '__main__':
    _,weights,rl,walk,src,shard,count = sys.argv
    src = Path(src)
    if shard=='aggregate':
        out = Path(count)
        episodes = unpack(out/'stream-routes.json.gz')['records']
        branches = {f'{s}-{i}-{t}':json.loads((src/f'{s}-{i}-erase-{t}.json').read_text())
                    for s,i,t,_ in selected(episodes)}
        pack(out,'adapt-replay.json.gz',branches)
        result = summarize(episodes,branches)
        (out/'adapt-replay.json').write_text(json.dumps(result,indent=2))
        print({k:v for k,v in result.items() if k!='rows'})
    else:
        bench = Bench(Path(rl).resolve(),Path(walk))
        friction = bench.m.geom_friction[bench.floor].copy()
        episodes = {str(s):{'adapted':[json.loads((src/f'{s}-{i}-adapted.json').read_text())
                                        for i in range(36000,36024)]} for s in SEEDS}
        models = {s:Continuous(Path(weights),s) for s in SEEDS}
        for fit,i,t,base in list(selected(episodes))[int(shard)::int(count)]:
            model = models[fit]
            reader = attach(model,Path(weights)/f'adapter{fit}.pt')
            rb = run(bench,model,i,'full',friction,erase=t,adapted=reader,schedule_seed=i-5000)
            assert rb[:t]==base[:t] and rb[t]['nearest']==base[t]['nearest']
            (src/f'{fit}-{i}-erase-{t}.json').write_text(json.dumps(rb[t:t+6],allow_nan=False))
