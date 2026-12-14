"""Archive feasibility. All radii are in metres. No resampling or new starts."""
from pathlib import Path
import csv
import gzip
import io
import json
import sys
import numpy as np
from window_data import (W, RADIUS, LABEL, COST, EPS, decoder, channel, banks,
                         choices, joint, pick, best)
from recovery_window import purchase_window

FIT_LABEL = dict(walk=('65 ms', '50 ms'), push=('Reverse × 0.65', 'Quadratic 2.4'))
METRICS = ['switch', 'perfect_switch', 'blind_buy', 'refuse', 'redirect', 'plus', 'minus',
           'unreachable', 'direct', 'blind_net', 'full_net', 'access_gain', 'switch_gain']


def sweep(e, bit, anchor):
    # All actual thresholds and extra checks in the open regions between them.
    levels = np.unique(np.r_[0., anchor, e[np.isfinite(e)]])
    middle = levels[:-1]+np.diff(levels)/2
    r = np.unique(np.r_[levels, middle, levels[-1]+1])
    y = e <= r[:, None, None, None]
    q = joint(y, bit)
    denied, allowed, b, f = choices(q)
    sw = (denied == 0) & (allowed > 0)
    perfect = y.any(-1).mean(-2)
    perfect_sw = (denied == 0) & (perfect[:, 1:].max(-1) > b[:, 0]+COST)
    # Independent use of the min-max endpoints, including all blind competitors.
    probs = bit[:, 1:, 1].T
    lo, hi = purchase_window(e[:, 0].tolist(), [(e[:, a+1].tolist(), pair)
                                                 for a, pair in enumerate(probs)])
    ideal, top = purchase_window(e[:, 0].tolist(), [(e[:, a].tolist(), (0, 1)) for a in (1, 2)])
    assert hi == top and ideal <= lo
    assert np.array_equal(sw, (lo <= r) & (r < hi))
    assert np.array_equal(perfect_sw, (ideal <= r) & (r < hi))
    separate = e.min(-1).max(0)
    common = e.max(0).min(-1)
    tv = abs(bit[1, :, 1]-bit[0, :, 1])
    active = (separate <= r[:, None]) & (r[:, None] < common)
    np.testing.assert_allclose(f-b, active*tv/2, atol=1e-14, rtol=0)
    gain = f.max(1)-b.max(1)
    assert np.all(gain >= -EPS)
    v = np.column_stack([sw, perfect_sw, denied > 0, allowed == 0,
                         (denied > 0) & (allowed != denied), allowed == 1, allowed == 2,
                         ~y.any((1, 2, 3)), b[:, 0], b.max(1), f.max(1), gain, sw*gain])
    assert np.all(v[:, [0, 2, 3]].sum(1) == 1)
    # Record every change in the reported metrics. Tied events are merged later.
    diff = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1])))
    keep = (diff != 0).any(1) | (r == 0)
    assert np.isin(r[keep], levels).all()
    detail = [lo, hi, ideal, int(lo < hi), int(ideal < hi), *separate, *common, *tv[1:]]
    return detail, r[keep], diff[keep], v[r == anchor][0], len(r)


def curve(events, n):
    r, ix = np.unique(np.concatenate([x[0] for x in events]), return_inverse=True)
    jumps = np.zeros((len(r), len(METRICS)))
    np.add.at(jumps, ix, np.vstack([x[1] for x in events]))
    values = jumps.cumsum(0)/n
    values[np.abs(values) < 1e-14] = 0.
    assert r[0] == 0 and np.all(values[:, 0] <= values[:, 1]+EPS)
    return r, values


def rule(q, truth):
    denied, allowed, _, _ = choices(q)
    blind = pick(truth.sum(-2), best(q.sum(-2)))
    informed = pick(truth, best(q)).sum(-1)
    fee = np.array([0., COST, COST])
    full = pick(informed-fee, allowed)
    mask = pick(blind-fee, allowed)
    no = pick(blind-fee, denied)
    assert np.allclose(full-no, (full-mask)+(mask-no))
    return dict(buy=allowed > 0, switch=(denied == 0) & (allowed > 0),
                redirect=(denied > 0) & (allowed != denied), net=full, denied_net=no,
                access=full-no, sensor=full-mask, motion=mask-no)


def direct_controls(train, query):
    stats = train['hit'][:, W, 0].mean(0)
    single = best(stats.mean((0, 1)))
    family = best(stats.mean(1))
    member = best(stats)
    y = query['hit'][:, W, 0].astype(float)
    one = y[..., single].mean(-1)
    by_family = pick(y, family[None, :, None]).mean(-1)
    known = pick(y, member[None]).mean(-1)
    # Are the sets of training-optimal direct suffixes disjoint across worlds?
    optimal = (stats >= stats.max(-1, keepdims=True)-EPS)
    different = ~optimal.all(1).any(-1)
    return dict(single=one, family=by_family, known=known, gain=known-by_family,
                over_single=known-one, nonoverlap=np.broadcast_to(different, one.shape),
                single_id=np.full_like(one, single), family_id=np.broadcast_to(family, one.shape),
                member0_id=np.broadcast_to(member[:, 0], one.shape),
                member1_id=np.broadcast_to(member[:, 1], one.shape))


def predict(train, query, task):
    dec = decoder(train['z'])
    def joint_at(d):
        return joint(d['hit'][:, W], channel(d['z'], dec, task))
    q, truth = joint_at(train), joint_at(query)
    sd = train['x'].std(0).clip(1e-8)
    local, freq = [], []
    for x, u in zip(query['x'], query['first']):
        group = np.flatnonzero(train['first'] == u)
        assert len(group) > 4
        dist = np.square((train['x'][group]-x)/sd).sum(1)
        local.append(q[group[np.argsort(dist, kind='stable')[:4]]].mean(0))
        freq.append(q[group].mean(0))
    return dict(local=rule(np.array(local), truth), frequency=rule(np.array(freq), truth),
                controls=direct_controls(train, query))


def public(fit, bank, task, split):
    # Empirical reference optimizing within each public cell of this split.
    truth = joint(bank['hit'][:, W], bank['bit'])
    u = bank['first']
    coarse = np.stack([truth[u == i].mean(0) for i in range(4)])[u]
    if split == 'val':
        out = predict(fit, bank, task)
    else:
        fold = np.arange(len(u))//4 % 4
        out = {}
        for k in range(4):
            def subset(rows):
                return {name: arr[rows] for name, arr in fit.items()}
            pred = predict(subset(fold != k), subset(fold == k), task)
            for name, cols in pred.items():
                dest = out.setdefault(name, {})
                for col, v in cols.items():
                    dest.setdefault(col, np.empty((len(u), 2), dtype=v.dtype))[fold == k] = v
    out['cell'] = rule(coarse, truth)
    return out


def describe(x, cols):
    paired = x[:, cols].mean(1)
    return [float(paired.mean()), float(paired.std(ddof=1)/np.sqrt(len(paired)))]


def analyze(task, split, fit, d, detail_writer, curve_writer):
    labels = LABEL[task] if split == 'val' else FIT_LABEL[task]
    count = len(d['first'])
    anchor = RADIUS[task]
    rows = []
    for i, j in np.ndindex(count, 2):
        diag, r, diff, v, checks = sweep(d['e'][i, W[j]], d['bit'][i, j], anchor)
        detail_writer.writerow([task, split, i, labels[j], *diag])
        rows.append((j, r, diff, v, diag, checks))
    values = np.stack([x[3] for x in rows]).reshape(count, 2, -1)
    methods = public(fit, d, task, split)
    result = {}
    for family, cols in [('pooled', [0, 1]), (labels[0], [0]), (labels[1], [1])]:
        group = [x for x in rows if x[0] in cols]
        r, v = curve([(x[1], x[2]) for x in group], len(group))
        np.testing.assert_allclose(v[np.searchsorted(r, anchor, side='right')-1],
                                   values[:, cols].mean((0, 1)), atol=1e-12)
        for radius, vec in zip(r, v):
            curve_writer.writerow([task, split, family, radius, *vec])
        measured = {k: describe(values[..., i], cols) for i, k in enumerate(METRICS)}
        policies = {name: {k: describe(x, cols) for k, x in data.items()}
                    for name, data in methods.items()}
        ctl = policies['controls']
        checks = dict(switch=measured['switch'][0] >= .1, refuse=measured['refuse'][0] >= .1,
                      gain=ctl['gain'][0] >= .1, baseline=.2 <= ctl['single'][0] <= .8,
                      different=ctl['nonoverlap'][0] == 1., decoding=.5 < .75)
        result[family] = dict(starts=count, contexts=len(group), anchor=anchor,
            checks=checks, passed=all(checks.values()), privileged=measured, public=policies,
            max_switch=float(v[:, 0].max()), max_perfect=float(v[:, 1].max()),
            any_window=sum(x[4][3] for x in group), any_perfect=sum(x[4][4] for x in group),
            max_access=float(v[:, -2].max()), max_switch_gain=float(v[:, -1].max()),
            changes=len(r), radii_checked=sum(x[5] for x in group))
    return result


def run(root):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = {task: banks(task) for task in RADIUS}
    result = {}
    with (root/'window_bounds.csv').open('w', newline='') as file, \
         gzip.GzipFile(filename=str(root/'window_curves.csv.gz'), mode='wb', mtime=0) as zipped, \
         io.TextIOWrapper(zipped, newline='', encoding='utf-8') as stream:
        detail, curves = [csv.writer(f, lineterminator='\n') for f in (file, stream)]
        detail.writerow(['task', 'split', 'row', 'family', 'L', 'U', 'perfect_L',
                         'nonempty', 'perfect_nonempty', 's0', 's_plus', 's_minus',
                         'h0', 'h_plus', 'h_minus', 'tv_plus', 'tv_minus'])
        curves.writerow(['task', 'split', 'family', 'radius_m', *METRICS])
        for split in ('fit', 'val'):
            result[split] = {}
            for task, (fit, val) in data.items():
                d = fit if split == 'fit' else val
                r = analyze(task, split, fit, d, detail, curves)
                result[split][task] = r
                print(split, task, r['pooled']['checks'], flush=True)
    result['passed'] = all(r['pooled']['passed'] for r in result['val'].values())
    (root/'window.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
