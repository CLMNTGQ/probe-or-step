"""Resample complete starts within schedule strata. Retain all paired arms."""
from pathlib import Path
import sys
import json
import gzip
import numpy as np
from route import ARMS, schedule, COST, ANGLE, RADIUS

SEEDS = range(31000,31024)
METHODS = ARMS + tuple('latent_'+k for k in ('full','blind','latest','myopic'))
rng = np.random.default_rng(8821)
indices = np.hstack([i+rng.integers(8,size=(5000,8)) for i in (0,8,16)])


def ci(x):
    means = x.mean(1)
    return [float(means.mean()), *np.quantile(means[indices].mean(1),[.025,.975]).tolist()]


def read(directory):
    return {arm: [json.loads((directory/f'{i}-{arm}.json').read_text()) for i in SEEDS]
            for arm in METHODS}


def report(records):
    def col(m,k):
        return np.array([[r[k] for r in run] for run in records[m]])
    output = {}
    for m in METHODS:
        g = col(m,'gesture')
        u = col(m,'utility')
        d = col(m,'distance')
        a = col(m,'yaw')
        up = col(m,'upright')
        assert g.shape == (24,16)
        np.testing.assert_allclose(u, -d/RADIUS-a/ANGLE-COST[g]-5*(~up))
        assert np.isfinite(u).all()
        if m in ('walk','roll'):
            assert np.all(g%2 == int(m=='roll'))
        if m.split('_')[-1] in ('full','blind','myopic','latest'):
            field = m.split('_')[-1]
            np.testing.assert_array_equal(g,col(m,'myopic' if field=='latest' else field).argmax(-1))
        ref = 'latent_full' if m.startswith('latent') else 'full'
        delta = col(ref,'utility')-u
        output[m] = dict(utility=ci(u), vs_arm=ci(delta), labelled_minus_arm=ci(col('full','utility')-u),
                         strata_gain=delta.reshape(3,8,16).mean((1,2)).tolist(),
                         hits=int(col(m,'hit').sum()), falls=int((~up[:,-1]).sum()),
                         mean_cm=100*d.mean(), rolls=int((g%2).sum()), by_block=(g%2).mean(0).tolist())
    for arm in ('full','latent_full'):
        g = col(arm,'gesture')
        roll = g%2
        transitions = [(i,t) for i,s in enumerate(SEEDS) for t in range(1,16)
                       if schedule(s)[t]!=schedule(s)[t-1]]
        counts = {}
        for offset in (-1,0,1,2):
            counts[str(offset)] = [int(sum(roll[i,t+offset] for i,t in transitions)),
                                   int(sum(roll[i%8,t+offset] for i,t in transitions))]
        output[arm]['around_change_vs_stable'] = counts
        for field in ('blind','myopic'):
            other = col(arm,field).argmax(-1)
            output[arm][field+'_disagreements'] = dict(action=int((other!=g).sum()),
                added_roll=int(((roll==1)&(other%2==0)).sum()),
                avoided_roll=int(((roll==0)&(other%2==1)).sum()))
        output[arm]['first_rolls'] = int(roll[:,0].sum())
        output[arm]['changes_across_identical_goals'] = int((roll[:,:8]!=roll[:,8:]).sum())
    return output


if __name__ == '__main__':
    src, dst = map(Path,sys.argv[1:])
    records = read(src)
    results = report(records)
    (dst/'summary.json').write_text(json.dumps(results,indent=2))
    raw = json.dumps(dict(schedules=[schedule(i) for i in SEEDS],records=records),separators=(',',':'))
    (dst/'routes.json.gz').write_bytes(gzip.compress(raw.encode(),mtime=0))
