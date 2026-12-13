"""Descriptive development contrasts. Keep physical pairs intact across laws."""
import json
import sys
import numpy as np
from sklearn.metrics import roc_auc_score
from adapt_laws import LAWS, METHODS, world
from hybrid_plan import table, PRICE
from hybrid_score import policy, crossed

UNKNOWN = ('quadratic', 'directional')


def observability(data):
    first = data['stable_first']
    mask = first <= 3
    # Both oracles know the physical pair. Only one knows the force law.
    branches = []
    for tag in ('stable', 'directional'):
        truth = world(data['settings'], tag)
        raw = np.stack([np.stack([table(truth, a, probe) for probe in (False, True)], 1)
                        for a in range(7)], 1)
        branches.append(raw[np.arange(48)[None, :, None], first])
    a, b = branches
    cost = np.array([0., PRICE])[:, None]
    def best(hits):
        return (hits-cost).max(axis=(-1, -2))
    aware = .5*(best(a)+best(b))
    blind = best(.5*(a+b))
    assert np.all(aware >= blind-1e-12)
    both = (a*b).max(-1)
    def mean(x):
        return float(100*x[mask].mean()) if mask.any() else None
    return dict(n=int(mask.sum()), total=mask.size, share=100*mask.mean(),
                common_skip=mean(both[..., 0]), common_probe=mean(both[..., 1]),
                common_either=mean(both.max(-1)), aware=mean(aware), blind=mean(blind),
                gap=mean(aware-blind), conflict=mean(aware > blind+1e-12))


def analyze(data, tags):
    interval = crossed(48, 230)
    def paired(x):
        return interval(x.mean(2))
    def get(name, field, n=512):
        return np.concatenate([data[f'{t}_{n}_{name}_{field}'] for t in tags], axis=2)
    def strategies(n):
        return {k: policy(get(k, 'hit', n), get(k, 'forecast', n)) for k in METHODS}
    methods = strategies(512)
    ctrl = strategies(1024)
    def mix(choice, reader):
        return np.where(choice['take'], reader['always'], reader['never'])
    def exchange(old, new):
        nn, nw, wn, ww = [mix(x, y) for x in (old, new) for y in (old, new)]
        choice = .5*((wn-nn)+(ww-nw))
        reader = .5*((nw-nn)+(ww-wn))
        assert np.allclose(choice+reader, ww-nn)
        return dict(cells=[100*x.mean() for x in (nn, nw, wn, ww)],
                    delta=paired(ww-nn), fixed_reader=paired(wn-nn),
                    choice=paired(choice), continuation=paired(reader),
                    interaction=paired(ww-wn-nw+nn))
    details = {}
    j = methods['jepa']
    for name, result in methods.items():
        u = result['utility']
        row = dict(net=100*u.mean(), success=100*result['success'].mean(),
                   take=100*result['take'].mean(), always=100*result['always'].mean(),
                   never=100*result['never'].mean(), sensor=paired(result['sensor']),
                   over_always=paired(u-result['always']), over_never=paired(u-result['never']),
                   jepa_gap=paired(j['utility']-u), by_fit=(100*u.mean((1, 2))).tolist(),
                   large=100*ctrl[name]['utility'].mean())
        if name in ('plain', 'bayes', 'jepa'):
            mse = get(name, 'mse')
            row['rmse_mm'] = (1000*np.sqrt(mse.mean((0, 1, 2)))).tolist()
            score = get(name, 'mismatch')
            base = data['stable_512_'+name+'_mismatch']
            def area(a, b):
                v = np.r_[a.ravel(), b.ravel()]
                return roc_auc_score(np.arange(v.size) >= a.size, v)
            row['auc'] = area(base, score)
            row['mismatch'] = float(score.mean())
        details[name] = row
    switches = {y: exchange(methods[x], methods[y]) for x, y in (
        ('narrow', 'fixed'), ('fixed', 'bayes'), ('plain_fixed', 'plain'),
        ('jepa_fixed', 'jepa'))}
    against = exchange(methods['bayes'], j)
    extra = ctrl['jepa']['utility']-ctrl['bayes']['utility']
    def sufficient(ci):
        return ci[0] >= 1 and ci[1] > 0
    row = details['jepa']
    checks = {name: sufficient(details[name]['jepa_gap'])
              for name in ('bayes', 'plain', 'jepa_fixed')}
    checks.update(always=sufficient(row['over_always']), never=sufficient(row['over_never']),
                  sensor=row['sensor'][1] > 0, timing=against['fixed_reader'][1] > 0,
                  numerical=extra.mean() > 0)
    return dict(methods=details, changes=switches, versus_bayes=against,
                large_gap=100*extra.mean(), checks=checks, passed=all(checks.values()))


def report(data):
    cases = {tag: analyze(data, [tag]) for tag in LAWS}
    return dict(seeds=data['seeds'].tolist(), unfamiliar=analyze(data, UNKNOWN),
                cases=cases, matched=observability(data),
                advance=all(cases[tag]['passed'] for tag in UNKNOWN))


if __name__ == '__main__':
    with np.load(sys.argv[1]) as raw:
        print(json.dumps(report(dict(raw)), indent=2, allow_nan=False, default=lambda x: x.item()))
