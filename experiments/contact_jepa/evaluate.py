"""Aggregate complete paired resets before inference, with separate replay audit."""
import sys
import gzip
import json
from pathlib import Path
import numpy as np
from route import schedule, COST, ANGLE, RADIUS
from network import SEEDS
from replay import events


def pack(out,name,data):
    raw = json.dumps(data,separators=(',',':'),allow_nan=False).encode()
    (out/name).write_bytes(gzip.compress(raw,mtime=0))


def unpack(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def read(src,archive):
    records = {}
    archived = unpack(archive)['records']
    for name in ('linear','labelled','smooth','original',*[f'{m}{s}' for m in ('jepa','direct') for s in SEEDS]):
        first = 31000 if name=='original' else 32000
        for arm in (('full','blind') if name.startswith(('jepa','smooth','original')) else ('full',)):
            records[name+'_'+arm] = [json.loads((src/f'{i}-{name}-{arm}.json').read_text())
                                     for i in range(first,first+24)]
    records['old_linear_full'] = archived['latent_full']
    records['old_labelled_full'] = archived['full']
    return records


def ci(x):
    assert x.shape==(24,)
    rng = np.random.default_rng(5151)
    ids = np.hstack([i+rng.integers(8,size=(5000,8)) for i in (0,8,16)])
    return dict(mean=float(x.mean()),ci95=np.quantile(x[ids].mean(1),[.025,.975]).tolist(),
                strata=x.reshape(3,8).mean(1).tolist())


def report(records):
    values, policies = {}, {}
    for key,runs in records.items():
        def col(name):
            return np.array([[r[name] for r in run] for run in runs])
        u,g = col('utility'),col('gesture')
        assert u.shape==(24,16) and np.isfinite(u).all()
        np.testing.assert_array_equal(g,col(key.split('_')[-1]).argmax(-1))
        np.testing.assert_allclose(col('belief').sum(-1),1)
        np.testing.assert_allclose(u,-col('distance')/RADIUS-col('yaw')/ANGLE-COST[g]-5*(~col('upright')))
        actual,blind = col('full').argmax(-1),col('blind').argmax(-1)
        values[key] = u.mean(1)
        policies[key] = dict(utility=ci(values[key]),rolls=int((g%2).sum()),hits=int(col('hit').sum()),
                             falls=int((~col('upright')[:,-1]).sum()),distance_mm=1000*col('distance').mean(),
                             extra=int(((actual%2==1)&(blind%2==0)).sum()),
                             avoided=int(((actual%2==0)&(blind%2==1)).sum()),
                             changes=int((actual!=blind).sum()))
    def average(mode,arm='full'):
        return np.mean([values[f'{mode}{s}_{arm}'] for s in SEEDS],axis=0)
    full = average('jepa')
    contrasts = dict(anticipation=ci(full-average('jepa','blind')),
                     vs_direct=ci(full-average('direct')),
                     vs_linear=ci(full-values['linear_full']),
                     vs_labelled=ci(full-values['labelled_full']),
                     smooth_gain=ci(values['smooth_full']-values['smooth_blind']),
                     old_gain=ci(values['original_full']-values['original_blind']),
                     old_vs_linear=ci(values['original_full']-values['old_linear_full']),
                     old_vs_labelled=ci(values['original_full']-values['old_labelled_full']))
    for s in SEEDS:
        contrasts[f'gain{s}'] = ci(values[f'jepa{s}_full']-values[f'jepa{s}_blind'])
    averages = dict(jepa=ci(full),blind=ci(average('jepa','blind')),direct=ci(average('direct')))
    return dict(averages=averages,contrasts=contrasts,policies=policies)


def audit(src,out):
    saved, cases = {}, []
    for fit,seed,t,base in events(src):
        g,w = base[t]['gesture'], int(np.argmax(base[t]['blind']))
        case = dict(fit=fit,seed=seed,t=t,predicted=base[t]['full'][g]-base[t]['full'][w])
        for kind in ('walk','erase'):
            key = f'fork-{fit}-{seed}-{t}-{kind}'
            run = json.loads((src/(key+'.json')).read_text())
            assert len(run)==min(6,16-t)
            assert run[0]['prior']==base[t]['prior']
            assert run[0]['gesture']==(g if kind=='erase' else w)
            saved[key] = run
            gain = [a['utility']-b['utility'] for a,b in zip(base[t:t+6],run)]
            case[kind] = sum(gain)
            if kind=='erase':
                case['first_divergence'] = next((i for i,(a,b) in enumerate(zip(base[t:],run))
                    if (a['gesture'],a['follow']) != (b['gesture'],b['follow'])),None)
                case['immediate'] = gain[0]
                case['changed'] = run[0]['follow']!=base[t]['follow']
        cases.append(case)
    pack(out,'replays.json.gz',saved)
    # Conditional on selecting an extra roll. Repeated fits and events share a reset.
    selected = sorted({c['seed'] for c in cases})
    rng = np.random.default_rng(81)
    idx = rng.integers(len(selected),size=(5000,len(selected)))
    summary = dict(events=len(cases),resets=len(selected),changes=sum(c['changed'] for c in cases))
    summary['divergence'] = {str(i):sum(c['first_divergence']==i for c in cases)
                             for i in [*range(6),None]}
    for k in ('predicted','walk','erase','immediate'):
        x = np.array([np.mean([c[k] for c in cases if c['seed']==s]) for s in selected])
        summary[k] = dict(mean=float(x.mean()),ci95=np.quantile(x[idx].mean(1),[.025,.975]).tolist())
    return dict(summary=summary,events=cases)


if __name__ == '__main__':
    src,out,archive = map(Path,sys.argv[1:4])
    if len(sys.argv)==5 and sys.argv[4]=='audit':
        results = audit(src,out)
        (out/'audit.json').write_text(json.dumps(results,indent=2))
        print(results['summary'])
    else:
        records = read(src,archive)
        results = report(records)
        pack(out,'routes.json.gz',dict(records={k:v for k,v in records.items() if not k.startswith('old_')},
                                       schedules=[schedule(31000+i) for i in range(24)]))
        (out/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False))
        print(results['averages'],results['contrasts'])
        for k,r in results['policies'].items():
            print(k,round(r['utility']['mean'],5),r['rolls'],r['hits'],r['falls'],r['extra'],r['avoided'])
