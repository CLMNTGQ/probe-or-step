"""Post hoc diagnostics. No changes to the archive screen or policies."""
import csv
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from window_data import banks, W, RADIUS, ROOT


def events(errors, p):
    # Re-derive attainable success directly from suffix masks at every finite
    # error. For two states, a two-bit code identifies which world(s) a plan serves.
    thresholds = np.unique(np.r_[0., errors[np.isfinite(errors)]])
    codes = ((errors[0] <= thresholds[:, None, None]).astype('u1')
             + 2*(errors[1] <= thresholds[:, None, None]).astype('u1'))
    a = (codes == 1).any(-1)
    b = (codes == 2).any(-1)
    both = (codes == 3).any(-1)
    blind = np.where(both, 1., .5*(a | b))
    perfect = np.where(both, 1., .5*(a.astype(float)+b))
    read = np.zeros_like(blind)
    for likelihood in (p, 1-p):
        read += .5*np.where(both, likelihood.sum(0), np.maximum(a*likelihood[0], b*likelihood[1]))
    direct = blind[:, 0]
    no = blind[:, 1:].max(1) <= direct+.05
    obs = no & (read[:, 1:].max(1) > direct+.05+1e-12)
    ideal = no & (perfect[:, 1:].max(1) > direct+.05)
    return thresholds, np.column_stack([obs, ideal]).astype(int)


def check(source, data, task, split):
    rows = []
    with gzip.open(source/'window_curves.csv.gz', 'rt') as stream:
        for x in csv.DictReader(stream):
            if (x['task'], x['split'], x['family']) == (task, split, 'pooled'):
                rows.append([float(x[k]) for k in ('radius_m', 'switch', 'perfect_switch')])
    rows = np.array(rows)
    all_events = []
    for i, j in np.ndindex(len(data['first']), 2):
        r, v = events(data['e'][i, W[j]], data['bit'][i, j, ..., 1])
        all_events.append((r, np.diff(v, axis=0, prepend=np.zeros((1, 2), int))))
    r, ix = np.unique(np.concatenate([x[0] for x in all_events]), return_inverse=True)
    changes = np.zeros((len(r), 2), int)
    np.add.at(changes, ix, np.vstack([v for _, v in all_events]))
    totals = changes.cumsum(0)
    j = np.searchsorted(rows[:, 0], r, side='right')-1
    np.testing.assert_allclose(totals, rows[j, 1:]*len(all_events), atol=1e-10, rtol=0)
    assert np.isin(rows[:, 0], r).all()
    # Report what the state label buys with same-bank optimization, avoiding
    # confusion between the transfer of a fitted table and perfect information.
    y = data['hit'][:, W, 0].astype(float)
    avg = y.mean(0)
    family = avg.mean(1).max(-1)
    informed = avg.max(-1).mean(1)
    assert np.all(informed >= family)
    paired = y.max(-1).mean(2)-y.mean(2).max(-1)
    assert np.all(paired >= 0)
    return dict(distinct_radii=len(r), max_count=totals.max(0).tolist(),
                anchor_count=totals[np.searchsorted(r, RADIUS[task], side='right')-1].tolist(),
                same_bank_family=family.tolist(), same_bank_known=informed.tolist(),
                same_bank_gain=float((informed-family).mean()), paired_direct_gain=float(paired.mean()))


if __name__ == '__main__':
    source = Path(sys.argv[1])
    summary = json.loads((source/'window.json').read_text())
    out = {}
    original = json.loads((ROOT/'fork.json').read_text())
    for task in RADIUS:
        out[task] = {}
        for split, data in zip(['fit', 'val'], banks(task)):
            a = check(source, data, task, split)
            out[task][split] = a
            row = summary[split][task]['pooled']
            assert a['max_count'] == [round(row[k]*row['contexts']) for k in ['max_switch','max_perfect']]
            if split == 'val':
                ref = original[task]['signed']['pooled']['oracle']
                assert a['anchor_count'] == [ref['switched'], ref['n_perfect']]
                for method, ref_name in [('frequency','frequency')]:
                    for key in ['net','buy','switch','redirect']:
                        assert abs(row['public'][method][key][0]*100 -
                                   original[task]['signed']['pooled']['models'][ref_name][key]) < 1e-10
    (source/'window_audit.json').write_text(json.dumps(out, indent=2)+'\n')
