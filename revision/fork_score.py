"""Exact enumeration over the two possible measurements, no Monte Carlo decisions."""
import sys
import json
from pathlib import Path
import numpy as np
from fork_data import WORLDS, joint
from hybrid_plan import PRICE
from hybrid_score import crossed

NAMES = ['frequency', 'local', 'direct', 'rollout', 'physics']
EPS = 1.e-12


def best(x):
    return (x >= x.max(-1, keepdims=True)-EPS).argmax(-1)


def pick(a, index):
    return np.take_along_axis(a, index[..., None], axis=-1)[..., 0]


def decide(q):
    # ... x movement x bit x suffix. Direct has a deterministic zero bit.
    assert q.min() >= 0 and np.all(q.max(-1).sum(-1) <= 1+EPS)
    marginal = q.sum(-2)
    b = marginal.max(-1)
    f = q.max(-1).sum(-1)
    assert np.all(f >= b-EPS) and np.allclose(f[..., 0], b[..., 0])
    fee = np.full(f.shape[-1], PRICE)
    fee[0] = 0.
    denied, allowed = best(b-fee), best(f-fee)
    assert not np.any((denied > 0) & (allowed == 0))
    return dict(denied=denied, allowed=allowed, blind=best(marginal), seen=best(q),
                low=b[..., 1:].max(-1)-b[..., 0], high=f[..., 1:].max(-1)-b[..., 0],
                switch=(denied == 0) & (allowed > 0),
                redirect=(denied > 0) & (denied != allowed))


def oracle(d, count):
    y = d['hits'][:, WORLDS, :count]
    bit = d['bit'][..., :count, :]
    truth = joint(d['hits'], d['bit'])[..., :count, :, :]
    shared = y.all(2).any(-1)
    possible = y.any(-1)
    conflict = possible.all(2) & ~shared
    tv = np.abs(bit[:, :, 0]-bit[:, :, 1]).sum(-1)/2
    blind = y.mean(2).max(-1)
    observed = truth.max(-1).sum(-1)
    perfect = possible.mean(2)
    assert np.allclose(observed, blind + conflict*tv/2)
    assert np.allclose(perfect, blind + conflict*.5)
    rule = decide(truth)
    # For 0 < price < 1/2, a blind win can improve only in half-unit steps.
    assert 0 < PRICE < .5
    direct = blind[..., 0]
    productive = conflict[..., 1:] & (tv[..., 1:] > 2*(PRICE+EPS))
    certificate = (direct == .5) & ~shared[..., 1:].any(-1) & productive.any(-1)
    assert np.array_equal(certificate, rule['switch'])
    can = perfect[..., 1:].max(-1) > direct+PRICE
    perfect_switch = can & (rule['denied'] == 0)
    viable = (direct == .5) & ~shared[..., 1:].any(-1) & conflict[..., 1:].any(-1)
    assert np.array_equal(perfect_switch, viable)
    assert np.all(~certificate | perfect_switch)
    def describe(cols):
        def pct(x):
            return 100*x[:, cols].mean()
        def mean(x):
            return x[:, cols].mean()
        return dict(n=int(certificate[:, cols].size), switched=int(certificate[:, cols].sum()),
                    n_perfect=int(perfect_switch[:, cols].sum()),
                    perfect_switch=pct(perfect_switch),
                    perfect_net=pct(np.maximum(direct, perfect[..., 1:].max(-1)-PRICE)),
                    blind_net=pct(np.maximum(direct, blind[..., 1:].max(-1)-PRICE)),
                    n_blind=int((rule['denied'][:, cols] > 0).sum()),
                    n_refuse=int((rule['allowed'][:, cols] == 0).sum()),
                    n_direct_shared=int(shared[:, cols, 0].sum()),
                    switch=pct(rule['switch']), direction=pct(rule['redirect']),
                    blind_buy=pct(rule['denied'] > 0), refuse=pct(rule['allowed'] == 0),
                    shared_direct=pct(shared[..., 0]), one_direct=pct(direct == .5),
                    no_direct=pct(direct == 0), perfect_buy=pct(can),
                    lower=mean(rule['low']), upper=mean(rule['high']),
                    width=mean(np.maximum(0, rule['high']-np.maximum(rule['low'], 0))),
                    net=pct(np.maximum(direct, observed[..., 1:].max(-1)-PRICE)),
                    signs=[dict(shared=pct(shared[..., a]), conflict=pct(conflict[..., a]),
                                tv=mean(tv[..., a]), sensor=pct(observed[..., a]-blind[..., a]),
                                conflict_observable=pct(productive[..., a-1]))
                           for a in range(1, count)])
    return truth, rule, {k: describe(s) for k, s in
                        [('pooled', slice(None)), ('first', [0]), ('second', [1])]}


def policies(d, count, truth):
    out = {}
    for key in NAMES:
        if key not in d:
            continue
        q = d[key][..., :count, :, :]
        if q.ndim == truth.ndim:
            q = np.broadcast_to(q, (5,)+q.shape)
        t = np.broadcast_to(truth, q.shape)
        rule = decide(q)
        free = pick(t.sum(-2), rule['blind'])
        read = pick(t, rule['seen']).sum(-1)
        fee = np.array([0., PRICE, PRICE])[:count]
        u = read-fee
        a = rule['allowed']
        sel = pick(u, a)
        masked = pick(free-fee, a)
        denied = pick(free-fee, rule['denied'])
        assert np.allclose(sel-denied, (sel-masked)+(masked-denied))
        out[key] = dict(**rule, utility=sel, values=u, denied_net=denied, sensor=sel-masked,
                        mask=masked, motion=masked-denied)
    return out


def evaluate(task, d, count):
    truth, oracle_rule, contexts = oracle(d, count)
    pol = policies(d, count, truth)
    roll = pol['rollout']
    result = {}
    for tag, idx in [('pooled', slice(None)), ('first', [0]), ('second', [1])]:
        interval = crossed(len(truth), 250 if task == 'walk' else 251)
        def ci(x):
            return interval(x[:, :, idx].mean(2))
        def avg(x):
            return x[:, :, idx].mean()
        rows = {}
        for name, a in pol.items():
            val = a['utility']
            prediction = a['switch']
            correct = prediction & oracle_rule['switch']
            flagged = avg(prediction)
            target = oracle_rule['switch'][:, idx].mean()
            row = dict(net=100*avg(val), buy=100*avg(a['allowed'] > 0),
                       reverse=100*avg(a['allowed'] == 2), switch=100*flagged,
                       redirect=100*avg(a['redirect']), denied=100*avg(a['denied_net']),
                       fixed=[100*avg(a['values'][..., k]) for k in range(count)],
                       sensor=ci(a['sensor']), motion=ci(a['motion']),
                       access=ci(val-a['denied_net']),
                       precision=avg(correct)/flagged if flagged else None,
                       recall=avg(correct)/target if target else None,
                       bias=flagged-target,
                       false_positive=avg(prediction & ~oracle_rule['switch']),
                       missed=avg(~prediction & oracle_rule['switch']),
                       endpoints=[avg(a[k]) for k in ('low', 'high')],
                       mae=[avg(np.abs(a[k]-oracle_rule[k])) for k in ('low', 'high')],
                       over_fixed=[ci(val-a['values'][..., k]) for k in range(count)],
                       versus=ci(roll['utility']-val), per_fit=(100*val[:, :, idx].mean((1, 2))).tolist())
            rows[name] = row
        local = pol['local']
        only = ci(pick(local['values'], roll['allowed'])-local['utility'])
        def enough(estimate):
            return estimate[0] >= 1 and estimate[1] > 0
        r = rows['rollout']
        checks = {name: enough(row['versus']) for name, row in rows.items() if name != 'rollout'}
        checks.update(fixed=all(enough(v) for v in r['over_fixed']), blind=enough(r['access']),
                      timing=enough(only), sensor=r['sensor'][1] > 0,
                      switches=contexts[tag]['switch'] >= 10, refuses=contexts[tag]['refuse'] >= 10)
        result[tag] = dict(oracle=contexts[tag], models=rows, only_choice=only,
                           checks=checks, passed=all(checks.values()))
    return result


def score(task, file):
    with np.load(file) as raw:
        d = dict(raw)
    return dict(seeds=d['seeds'].tolist(), positive=evaluate(task, d, 2), signed=evaluate(task, d, 3))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    out = {k: score(k, root/f'fork_{k}_values.npz') for k in ('walk', 'push')}
    out['passed'] = all(out[k]['signed']['pooled']['passed'] for k in ('walk', 'push'))
    print(json.dumps(out, indent=2, allow_nan=False, default=lambda x: x.item()))
