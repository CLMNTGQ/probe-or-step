"""Audit decision ceilings from archived endpoints. Standard library only."""
import argparse
import csv
from itertools import product
from math import erfc, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIORS = (.1, .5, .9)
FEES = (0, 1, 5, 10)
TOL = 1e-12
LAUNCHES = (0., .15, .24, .42, .50, .60)
BINARY = (0, 1)


def close(x, y):
    if not abs(x - float(y)) <= 1e-9:
        raise ValueError(f'Archived or analytical score mismatch: {x} vs {y}')


def read(folder, table):
    with (ROOT / folder / 'results' / (table + '.csv')).open() as f:
        yield from csv.DictReader(f)


def key(r):
    return r.get('contrast', 'threshold'), r.get('link', r.get('level')), float(r['kg'])


def unique(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f'Duplicate key {k}')
        result[k] = v
    return result


def masks(pair, goal):
    return tuple({i for i in range(25) if abs(float(r[f'x200_{i}']) - goal) <= 2.5}
                 for r in pair)


def category(a, b):
    if a & b:
        return 'shared'
    if a and b:
        return 'conflict'
    return 'one' if a or b else 'neither'


def channel(pair, nominal, name):
    threshold = sum(float(r[name]) for r in nominal) / 2
    z = [(float(r[name]) - threshold) / (1.5 * sqrt(2)) for r in pair]
    return [[erfc(x) / 2, erfc(-x) / 2] for x in z]


def choose(weights, good):
    """Only four possible success patterns, even with 25 corrections."""
    gains = [sum(weights[w] for w in BINARY if a in good[w]) for a in range(25)]
    a = next(i for i, g in enumerate(gains) if g >= max(gains) - TOL)
    return gains[a], a


def fixed(good, p, early, late):
    prior = (1-p, p)
    free = both = exchange = 0.
    for i in BINARY:
        joint = [prior[w]*early[w][i] for w in BINARY]
        free += choose(joint, good)[0]
        if not sum(joint):
            continue
        for j in BINARY:
            pair = [joint[w]*late[w][j] for w in BINARY]
            score, action = choose(pair, good)
            both += score
            # Reuse the same decoder after drawing the second bit from P(late | early).
            exchange += sum(pair)/sum(joint)*sum(joint[w] for w in BINARY if action in good[w])
    blind = choose(prior, good)[0]
    uninterrupted = sum(prior[w] for w in BINARY if 12 in good[w])
    perfect = sum(prior[w] for w in BINARY if good[w])
    assert uninterrupted <= blind + TOL and blind <= free + 2*TOL
    assert exchange <= free + 2*TOL and free <= both + 4*TOL and both <= perfect + 4*TOL
    return dict(kind=category(*good), free=free, two=both, exchanged=exchange,
                blind=blind, uninterrupted=uninterrupted, perfect=perfect)


def audit(menu, fee):
    """Compare every tied free option with optional access at the same price."""
    def best(k, choices=menu):
        return max(menu[v][k] for v in choices)
    f = best('free')
    ties = [v for v in menu if menu[v]['free'] >= f - TOL]
    j = min(v for v in menu if menu[v]['two'] >= best('two') - TOL)
    paid = menu[j]['two']
    exchange = menu[j]['exchanged']
    net = paid - fee/100 - f
    extra = paid - fee/100 - max(f, best('two', ties) - fee/100)
    info_net = paid - fee/100 - exchange
    headroom = best('perfect') - f
    ideal_extra = best('perfect') - fee/100 - max(f, best('perfect', ties) - fee/100)
    assert extra <= net + TOL and net <= headroom - fee/100 + 4*TOL
    return dict(free=f, perfect=best('perfect'), blind=best('blind'),
                uninterrupted=best('uninterrupted'), wait_free=menu[0.]['free'],
                paid=paid, paid_launch=j, matched_free=menu[j]['free'], exchange=exchange,
                free_ties=' '.join(map(str, ties)), paid_on_free_set=best('two', ties),
                headroom=headroom, ideal_extra=ideal_extra, net=net, extra=extra,
                affordable=int(headroom > fee/100 + TOL), buy=int(min(net, info_net) > TOL),
                change=int(min(extra, info_net) > TOL))


def certificate(menu, p):
    """Nominal midpoint bits only. Compare exact archived gaps before probability rounding."""
    conflicts = [v for v, r in menu.items() if r['kind'] == 'conflict']
    shared = any(r['kind'] == 'shared' for r in menu.values())
    if not conflicts or shared:
        return ('shared' if shared else 'no conflict'), '', 0.
    early, late = (max(menu[v][k] for v in conflicts) for k in ('gap40', 'gap100'))
    dominant = [v for v in conflicts if menu[v]['gap40'] == early and menu[v]['gap100'] == late]
    return ('dominant' if dominant else 'unresolved'), ' '.join(map(str, dominant)), min(
        p, 1-p, bit_error(early))


def bit_error(gap):
    return erfc(gap/(3*sqrt(2)))/2


def options(motions, context, k, goal, p, speeds):
    menu = {}
    for v in speeds:
        pair = [motions[context, k, v, w] for w in BINARY]
        nominal = [motions[context, 200, v, w] for w in BINARY]
        names = ('early_mm', 'late_mm') if context[0] == 'threshold' else ('x40', 'x100')
        row = fixed(masks(pair, goal), p, *(channel(pair, nominal, n) for n in names))
        if k == 200:
            row['gap40'], row['gap100'] = (abs(float(pair[0][n])-float(pair[1][n])) for n in names)
            if p == .5 and row['kind'] == 'conflict':
                close(row['two'], 1 - bit_error(max(row['gap40'], row['gap100'])))
        menu[v] = row
    return menu


def verify_price(s, r, threshold):
    for k in ('free', 'perfect', 'blind', 'wait_free', 'matched_free', 'exchange'):
        close(s[k], r[k])
    close(s['paid'], r['paid' if threshold else 'two'])
    close(s['paid_launch'], r['paid_launch' if threshold else 'two_launch'])
    close(s['uninterrupted'], r['no_correction' if threshold else 'uninterrupted'])
    close(s['net'], float(r['net_pts'])/100)
    assert s['buy'] == int(r['buy'])
    if threshold:
        assert s['free_ties'] == r['free_ties'] and s['change'] == int(r['must_change'])
        close(s['paid_on_free_set'], r['paid_on_free_set'])
    else:
        assert s['buy'] == int(r['beats_both'])


def inspect(folder):
    threshold = folder == 'active_test'
    speeds = LAUNCHES if threshold else (0., .24, .42, .60)
    caps = (.60, .42) if threshold else (.60,)
    motions = unique(((key(r), int(r.get('k', 200)), float(r['launch']), int(r['world'])), r)
                     for r in read(folder, 'motions'))
    fixed_rows = unique(((key(r), int(r['goal_mm']), float(r['p']), float(r['launch'])), r)
                        for r in read(folder, 'launches'))
    prices = unique(((key(r), int(r['goal_mm']), float(r['p']), float(r.get('cap', .6)),
                      int(r['fee_pts'])), r) for r in read(folder, 'prices'))
    contexts = sorted({q[0] for q in motions})
    assert len(contexts) == (15 if threshold else 24)
    assert len(motions) == (540 if threshold else 192)
    results, stress = [], []
    for context, goal, p in product(contexts, (-10, 10), PRIORS):
        menu = options(motions, context, 200, goal, p, speeds)
        for v, row in menu.items():
            r = fixed_rows.pop((context, goal, p, v))
            for k in ('free', 'two', 'blind', 'perfect', 'uninterrupted', 'exchanged'):
                close(row[k], r[k])
            assert (row['kind'] == 'conflict') == bool(int(r['conflict' if threshold else 'disjoint']))
        for cap in caps:
            allowed = {v: row for v, row in menu.items() if v <= cap}
            reason, witness, h = certificate(allowed, p)
            for fee in FEES:
                scores = audit(allowed, fee)
                close(scores['headroom'], h)
                verify_price(scores, prices.pop((context, goal, p, cap, fee)), threshold)
                if reason != 'unresolved':
                    assert scores['change'] == 0
                results.append(dict(contrast=context[0], setting=context[1], kg=context[2],
                                    goal_mm=goal, cap=cap, p=p, fee_pts=fee,
                                    certificate=reason, dominant=witness, **scores))
    assert not prices and not fixed_rows
    if threshold:
        for r in read(folder, 'stress'):
            k, p, goal = int(r['true_k']), float(r['true_p']), int(r['goal_mm'])
            menu = options(motions, key(r), k, goal, p, speeds)
            s = audit(menu, 5)
            close(max(s['free'], s['paid']-.05), r['oracle'])
            assert s['buy'] == int(r['true_buy'])
            stress.append(dict(true_k=k, p=p, **s))
        assert len(stress) == 270
    return results, stress


def groups(rows, keys):
    for values in sorted({tuple(r[k] for k in keys) for r in rows}):
        group = [r for r in rows if tuple(r[k] for k in keys) == values]
        yield dict(**dict(zip(keys, values, strict=True)), contexts=len(group),
                   above_fee=sum(r['affordable'] for r in group),
                   buys=sum(r['buy'] for r in group), changes=sum(r['change'] for r in group),
                   max_headroom=max(r['headroom'] for r in group), max_net=max(r['net'] for r in group))


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: (format(x if abs(x) > TOL else 0., '.12g')
                            if isinstance(x, float) else x) for k, x in r.items()})


def run(out):
    rows, _ = inspect('fixtures')
    active, stress = inspect('active_test')
    rows.extend(active)
    assert len(rows) == 1296
    out.mkdir(exist_ok=True, parents=True)
    write(out/'primary.csv', [r for r in rows if r['p'] == .5 and r['fee_pts'] == 5])
    write(out/'grid.csv', list(groups(rows, ('contrast', 'cap', 'p', 'fee_pts'))))
    write(out/'stress.csv', list(groups(stress, ('true_k', 'p'))))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    run(parser.parse_args().out)
