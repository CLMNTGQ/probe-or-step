"""Finite two-bit control problem on a horizontal guide. All probabilities integrated exactly."""
import argparse
import csv
from itertools import product
from math import erfc, sqrt
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'fixtures'))
from dynamics import simulate
from value import CORR, GOALS, PRICES, PRIORS, TOL, choose, evaluate, write

MASS = (.55, 1., 1.45)
SPRINGS = (180, 200, 220)
LINKS = ('unlinked', 'locked', 'mobile35', 'mobile140', 'mobile560')
SPEED = np.array([0., .15, .24, .42, .50, .60])
CAPS = (.60, .42)
CASES = list(product(SPRINGS, LINKS, MASS))


def motion(h, reverse=False):
    """Output mm at 40 and 100 ms, sampled peak through 100 ms, and 25 corrected endpoints."""
    k = np.array([c[0] for c in CASES])[:, None, None, None]
    m = np.array([c[2] for c in CASES])[:, None, None, None]
    links = np.array([c[1] for c in CASES])[:, None, None, None]
    second = np.array([int(c[1][6:]) if c[1].startswith('mobile') else 0
                       for c in CASES])[:, None, None, None]
    coupled = links != 'unlinked'
    mobile = second > 0
    b = np.array([1., 0.] if reverse else [0., 1.])[None, :, None, None]

    def rhs(state):
        x, v, r, y, w = state
        force = coupled * (95 * (x-y) + v-w)
        load = 260 * b * np.maximum(x-.010, 0)
        a = (-k*x - 3*v - 80*(x-r) - load - force) / m
        return np.stack((v, a, (x-r)/.16, w, mobile * (force-second*y-1.2*w)/.45))

    def advance(z):
        p = rhs(z)
        q = rhs(z + (.5*h)*p)
        u = rhs(z + (.5*h)*q)
        v = rhs(z + h*u)
        return z + (h/6)*(p + 2*q + 2*u + v)

    n = round(.100/h)
    assert abs(n*h-.1) < TOL and abs(round(.04/h)*h-.04) < TOL
    z = np.zeros((5, len(CASES), 2, len(SPEED), 1))
    z[1] = SPEED[:, None]
    peak = z[0].copy()
    for step in range(1, n+1):
        z = advance(z)
        peak = np.maximum(peak, z[0])
        if step == round(.04/h):
            early = z[0]
    fork = np.repeat(z, len(CORR), axis=-1)
    fork[1] += CORR
    for _ in range(n):
        fork = advance(fork)
    result = np.concatenate((early, z[0], peak, fork[0]), axis=-1)*1000
    assert np.isfinite(result).all()
    return result[:, ::-1] if reverse else result


def unlinked_error(data, h):
    idx = np.array([c[1]=='unlinked' for c in CASES])
    k, m = [np.array([c[j] for c in CASES])[idx, None, None] for j in (0, 2)]
    x = simulate(m, k, .16, SPEED, np.array([1, 2])[:, None], h)
    observed = data[idx][..., [0, 1, 3 + np.flatnonzero(CORR == 0).item()]]
    return float(np.max(abs(observed - x[..., [1, 4, 9]])))


def probabilities(positions, threshold):
    a = (positions-threshold)/(1.5*sqrt(2.))
    return np.array([[.5*erfc(u), .5*erfc(-u)] for u in a])


def packet(block, thresholds, p, goal, null=False):
    """Only bit likelihoods, candidate outcomes and priors are used to choose a policy."""
    win = abs(block[:, 3:]-goal) <= 2.5
    free = probabilities(block[:, 0], thresholds[0])
    paid = probabilities(block[:, 1], thresholds[1])
    if null:
        paid.fill(.5)
    return win, np.array([1-p, p]), free, paid


def launch_options(pair, thresholds, p, goal):
    result = []
    for j in range(len(SPEED)):
        data = packet(pair[:, j], thresholds[j], p, goal)
        values = evaluate(*data)
        null = evaluate(*packet(pair[:, j], thresholds[j], p, goal, null=True))
        assert abs(null['two']-values['free']) < 5*TOL
        win = data[0]
        conflict = win.any(axis=1).all() and not win.all(axis=0).any()
        result.append(dict(**values, conflict=int(conflict),
                           activated=int(pair[1, j, 2] > 10),
                           null_gain_pts=100*(null['two']-null['free'])))
    return result


def decision(options, cap, fee):
    n = int(np.sum(SPEED <= cap))
    def scores(field):
        return np.array([v[field] for v in options[:n]])
    def lowest(mask):
        return SPEED[np.flatnonzero(mask)[0]] if mask.any() else ''
    free, paid, exchange = map(scores, ('free', 'two', 'exchanged'))
    i, j = choose(free), choose(paid)
    free_set = free >= free.max()-TOL
    cost = fee/100
    net = paid-cost
    stay = max(free.max(), net[free_set].max())
    gain = net[j]-free.max()
    extra = net[j]-stay
    info = net[j]-exchange[j]
    change = (net > stay+TOL) & (net > exchange+TOL)
    if extra > TOL:
        assert not free_set[j]
    return dict(cap=cap, fee_pts=fee, free_launch=SPEED[i], paid_launch=SPEED[j],
                free_ties=' '.join(map(str, SPEED[:n][free_set])), free=free.max(),
                paid=paid[j], paid_on_free_set=paid[free_set].max(), stay=stay,
                exchange=exchange[j], matched_free=free[j], blind=scores('blind').max(),
                no_correction=scores('uninterrupted').max(), perfect=scores('perfect').max(),
                wait_free=free[0], wait_paid=paid[0], first_active=lowest(scores('activated')),
                first_useful=lowest((net > free.max()+TOL) & (net > exchange+TOL)),
                first_change=lowest(change), net_pts=100*gain,
                extra_pts=100*extra, exchange_net_pts=100*info,
                buy=int(gain>TOL), must_change=int(min(extra, info)>TOL))


def apply(rule, law, use_paid):
    """Evaluate the exact nominal rule under a possibly shifted physical distribution."""
    win, prior, free, paid = law
    joint = prior[:, None]*free
    if use_paid:
        joint = (joint[:, :, None]*paid[:, None, :]).reshape(2, 4)
    indices = list(map(int, rule.split()))
    return (joint*win[:, indices]).sum()


def stress(data, key, thresholds, nominal, rule):
    paid = bool(rule['buy'])
    choice = lambda field: int(np.flatnonzero(SPEED == rule[field])[0])
    j = choice('paid_launch') if paid else choice('free_launch')
    i = choice('free_launch')
    fee = rule['fee_pts']/100
    for k,p in product(SPRINGS, PRIORS):
        block = data[CASES.index((k, key['link'], key['kg']))]
        goal = key['goal_mm']
        def performance(action, read):
            true = packet(block[:, action], thresholds[action], p, goal)
            return apply(nominal[action]['two_rule' if read else 'free_rule'], true, read)
        fixed = performance(j, paid)-paid*fee
        free = performance(i, False)
        true = decision(launch_options(block, thresholds, p, goal), .60, rule['fee_pts'])
        oracle = max(true['paid']-fee, true['free'])
        assert fixed <= oracle+1e-10
        yield dict(**key, true_k=k, true_p=p, buy=int(paid), true_buy=true['buy'],
                   proceeds=fixed, free_fixed=free, oracle=oracle,
                   gain_pts=100*(fixed-free), regret_pts=100*(oracle-fixed),
                   buy_flip=int(paid!=true['buy']), harm=int(fixed<free-TOL))


def study(data, detailed=False):
    fixed, prices, shifted = [], [], []
    for link,m in product(LINKS, MASS):
        pair = data[CASES.index((200, link, m))]
        thresholds = pair[:, :, :2].mean(0)
        for goal,p in product(GOALS, PRIORS):
            key = dict(link=link, kg=m, goal_mm=goal, p=p)
            options = launch_options(pair, thresholds, p, goal)
            fixed.extend(dict(**key, launch=v, **r) for v,r in zip(SPEED, options, strict=True))
            for cap,fee in product(CAPS, PRICES):
                rule = decision(options, cap, fee)
                prices.append(dict(**key, **rule))
                if detailed and cap==.60 and fee==5 and p==.5:
                    shifted.extend(stress(data, key, thresholds, options, rule))
    return fixed, prices, shifted


def historical():
    with (ROOT.parent/'fixtures/results/launches.csv').open() as f:
        archived = list(csv.DictReader(f))
    for label in ('stiffness', 'relaxation'):
        paid, needed, overlap = 0, 0, 0
        for level,m,goal in product(range(4), MASS, GOALS):
            group = [r for r in archived if r['contrast']==label and int(r['level'])==level
                     and float(r['kg'])==m and int(r['goal_mm'])==goal and float(r['p'])==.5]
            assert len(group)==4
            a,b = [np.array([float(r[k]) for r in group]) for k in ('free','two')]
            ties = a >= a.max()-TOL
            if b.max()-.05 > a.max()+TOL:
                paid += 1
                needed += int(b.max()>b[ties].max()+TOL)
                overlap += int(b.max()<=b[ties].max()+TOL)
        yield dict(contrast=label, contexts=24, buys=paid, free_overlap=overlap, must_change=needed)


def summary(prices):
    for cap,p,fee,link in product(CAPS, PRIORS, PRICES, LINKS):
        group = [r for r in prices if (r['cap'],r['p'],r['fee_pts'],r['link'])==(cap,p,fee,link)]
        assert len(group)==6
        yield dict(cap=cap,p=p,fee_pts=fee,link=link,contexts=len(group),
                   buys=sum(r['buy'] for r in group), changes=sum(r['must_change'] for r in group),
                   max_net_pts=max(r['net_pts'] for r in group),
                   max_extra_pts=max(r['extra_pts'] for r in group))


def paths(x):
    for i,(k,mode,m) in enumerate(CASES):
        for j,speed in enumerate(SPEED):
            for w in range(2):
                block = x[i,w,j]
                yield dict(k=k,link=mode,kg=m,launch=speed,world=w,
                           early_mm=block[0],late_mm=block[1],peak_mm=block[2],
                           **{f'x200_{j}':v for j,v in enumerate(block[3:])})


def run(out):
    x,y = motion(.0005), motion(.00025)
    for h,block in [(.0005,x),(.00025,y)]:
        np.testing.assert_array_equal(block, motion(h,reverse=True))
    a,b = unlinked_error(x,.0005),unlinked_error(y,.00025)
    fixed,prices,shifted = study(x,True)
    _,fine,stress_fine = study(y,True)
    flips = lambda g: np.count_nonzero((abs(x[...,3:]-g)<=2.5)!=(abs(y[...,3:]-g)<=2.5))
    checks = dict(branches=x[...,3:].size, reference_error_05_mm=a,reference_error_025_mm=b,
                  max40_mm=abs(x[...,0]-y[...,0]).max(),max100_mm=abs(x[...,1]-y[...,1]).max(),
                  max200_mm=abs(x[...,3:]-y[...,3:]).max(),flips=sum(map(flips,GOALS)),
                  buy_flips_5=sum(q['buy']!=r['buy'] for q,r in zip(prices,fine,strict=True) if q['fee_pts']==5),
                  change_flips_5=sum(q['must_change']!=r['must_change'] for q,r in zip(prices,fine,strict=True) if q['fee_pts']==5),
                  stress_flips=sum(q['true_buy']!=r['true_buy'] for q,r in zip(shifted,stress_fine,strict=True)),
                  null_max_pts=max(abs(q['null_gain_pts']) for q in fixed))
    out.mkdir(exist_ok=True,parents=True)
    for name,rows in [('checks',[checks]),('history',list(historical())),('launches',fixed),
                      ('prices',prices),('summary',list(summary(prices))),
                      ('stress',shifted),('motions',list(paths(x)))]:
        write(out/(name+'.csv'),rows)
    print(checks)
    if max(a,b)>1e-9 or checks['flips'] or checks['buy_flips_5'] or checks['change_flips_5'] or checks['stress_flips']:
        raise RuntimeError('Unstable decisions, retain the failed rows.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
