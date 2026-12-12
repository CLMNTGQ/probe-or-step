"""Rescore continuous predictions, with paired bootstrap over whole resets."""
from pathlib import Path
import sys
import json
import numpy as np
from continuous import ARMS, Continuous, SEEDS, KEEP, schedule, RADIUS, ANGLE, COST
from evaluate import ci,pack,unpack


def read(src):
    episodes = {str(fit):{arm:[json.loads((src/f'{fit}-{i}-{arm}.json').read_text())
                               for i in range(33000,33024)] for arm in ARMS} for fit in SEEDS}
    erased = {p.stem:json.loads(p.read_text()) for p in src.glob('*-erase-*.json')}
    return dict(records=episodes,erased=erased,schedules=[schedule(i) for i in range(31000,31024)])


def analyse(data,weights):
    scores = {a:[] for a in ARMS}
    details,events = {},[]
    for fit in SEEDS:
        runs = data['records'][str(fit)]
        models = {k:Continuous(weights,fit,k) for k in (.5,1.,2.)}
        checks = {}
        for arm in ARMS:
            def col(k):
                return np.array([[r[k] for r in run] for run in runs[arm]])
            actual = col('utility')
            g = col('gesture')
            assert actual.shape==(24,16)
            np.testing.assert_allclose(actual,-col('distance')/RADIUS-col('yaw')/ANGLE-COST[g]-5*(~col('upright')))
            np.testing.assert_allclose(col('belief').sum(-1),1)
            np.testing.assert_allclose(col('prior')[:,1:],KEEP*col('belief')[:,:-1]+(1-KEEP)/48)
            assert all(r['gesture']==np.argmax(r['scores'][arm]) for run in runs[arm] for r in run)
            scores[arm].append(actual.mean(1))
            checks[arm] = dict(utility=float(actual.mean()),rolls=int((g%2).sum()),hits=int(col('hit').sum()),
                               falls=int((~col('upright')[:,-1]).sum()),distance_mm=1000*col('distance').mean(),
                               first_nearest=float(np.median(col('nearest')[:,0])),
                               later_nearest=float(np.median(col('nearest')[:,1:])))
        flags = {k:set() for k in models}
        avoided = 0
        for i,run in enumerate(runs['full']):
            for t,row in enumerate(run):
                for k,model in models.items():
                    q = model.plan(t,np.array(row['prior']))
                    if k==1.:
                        for a in ARMS:
                            np.testing.assert_allclose(q[a],row['scores'][a])
                    np.testing.assert_allclose(q['full'][::2],q['blind'][::2])
                    assert np.all(q['full']>=q['blind']-1e-10)
                    if q['full'].argmax()%2==1 and q['blind'].argmax()%2==0:
                        flags[k].add((i,t))
                if row['gesture']%2==0 and np.argmax(row['scores']['blind'])%2==1:
                    avoided+=1
                if (i,t) in flags[1.]:
                    rb = data['erased'][f'{fit}-{33000+i}-erase-{t}']
                    assert rb[0]['belief']==row['prior'] and rb[0]['gesture']==row['gesture']
                    first = next((j for j,(a,b) in enumerate(zip(run[t:],rb))
                                  if (a['gesture'],a['follow'])!=(b['gesture'],b['follow'])),None)
                    events.append(dict(fit=fit,reset=i,t=t,first=first,
                                       gain=sum(a['utility']-b['utility'] for a,b in zip(run[t:],rb))))
        checks['avoided'] = avoided
        checks['widths'] = models[1.].width.tolist()
        checks['sensitivity'] = {str(k):[len(f),len(f & flags[1.])] for k,f in flags.items()}
        details[str(fit)] = checks
    assert len(data['erased'])==len(events)
    means = {k:np.mean(v,0) for k,v in scores.items()}
    report = dict(arms={k:ci(v) for k,v in means.items()},gain=ci(means['full']-means['blind']),
                  vs_one=ci(means['full']-means['one']),details=details,events=events)
    if events:
        selected = sorted({e['reset'] for e in events})
        x = np.array([np.mean([e['gain'] for e in events if e['reset']==i]) for i in selected])
        idx = np.random.default_rng(815).integers(len(x),size=(5000,len(x)))
        report['erase'] = dict(n=len(events),resets=len(x),mean=x.mean(),
                               ci95=np.quantile(x[idx].mean(1),[.025,.975]).tolist(),
                               immediate=sum(e['first']==0 for e in events),
                               later=sum(e['first'] is not None and e['first']>0 for e in events))
    return report


if __name__ == '__main__':
    src,weights,out = map(Path,sys.argv[1:])
    data = read(src)
    pack(out,'continuous.json.gz',data)
    report = analyse(unpack(out/'continuous.json.gz'),weights)
    (out/'continuous.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print({k:v for k,v in report.items() if k not in ('details','events')})
