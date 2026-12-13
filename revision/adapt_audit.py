"""Post hoc paired replay from amendment 14 archives only. No new action selection."""
import json
from pathlib import Path
import sys
import numpy as np
from adapt_laws import METHODS
from hybrid_plan import PAIR
from hybrid_score import policy

root = Path(sys.argv[1])
with np.load(root/'adapt.npz') as raw:
    d = dict(raw)


def selected(name, law, n=512):
    prefix = f'{law}_{n}_{name}_'
    q = policy(d[prefix+'hit'], d[prefix+'forecast'])
    def arm(k):
        return np.where(q['take'], d[prefix+k][..., 2], d[prefix+k][..., 0])
    return q['take'], PAIR[arm('suffix')], arm('hit'), q['utility']


def directional(name):
    mask = d['stable_first'] <= 3
    take, suffix, stable, u = selected(name, 'stable')
    decision, pair, shifted, v = selected(name, 'directional')
    assert np.array_equal(take[mask], decision[mask])
    assert np.array_equal(pair[mask], suffix[mask])
    reverse = (suffix > 3).any(-1)
    assert np.array_equal(stable[mask & ~reverse], shifted[mask & ~reverse])
    def count(x):
        return int((mask & x).sum())
    spoiled, rescued = stable & ~shifted, shifted & ~stable
    assert np.isclose((u-v)[mask].sum(), count(spoiled)-count(rescued))
    return dict(n=count(mask), reverse=count(reverse), spoiled=count(spoiled),
                rescued=count(rescued), stable=count(stable), shifted=count(shifted),
                optional=count(take), net_drop=100*(u-v)[mask].mean())


def subset(law):
    out = []
    for n in (512, 1024):
        values = [selected(name, law, n)[-1][:, :12, :4] for name in ('jepa', 'bayes')]
        out.append(100*(values[0]-values[1]).mean())
    return out


if __name__ == '__main__':
    rows = {name: directional(name) for name in METHODS}
    sub = {law: subset(law) for law in ('quadratic', 'directional')}
    sub['mean'] = np.mean(list(sub.values()), axis=0).tolist()
    with (root/'adapt_audit.json').open('w') as f:
        json.dump(dict(prefix=rows, subset=sub), f, indent=2, allow_nan=False)
    lines = ['# Post hoc checks on the same recorded decisions', '',
             'No refitting or new outcomes. Condition on identical ordinary histories with no negative command. '
             'The optional positive pulse and its noisy observation are also identical across paired worlds. '
             'Each row counts fit–object–noise histories, not independent objects.', '',
             '| Model | Histories | Reverse in suffix | Stable successes | Shifted successes | Lost | Recovered | Net drop (points) |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name, row in rows.items():
        fields = [str(row[k]) for k in ('n','reverse','stable','shifted','spoiled','rescued')]
        lines.append(f"| {name} | "+' | '.join(fields)+f" | {row['net_drop']:.2f} |")
    lines += ['', 'The replay verifies the same purchase and suffix in both worlds and identical success '
              'when the suffix contains no reverse command. A reverse suffix is necessary for an outcome change '
              'here by construction. The comparison cannot show whether a different probe would pay for itself.', '',
              '## Same numerical subset at both budgets', '',
              'Adaptive JEPA minus adaptive Bayes on the same first 12 physical pairs and first four noise draws. '
              'Both the number of hypotheses and the number of prospective samples change.', '',
              '| Law | 512 × 64 | 1,024 × 128 |', '|---|---:|---:|']
    for name, (a, b) in sub.items():
        lines.append(f'| {name} | {a:+.2f} | {b:+.2f} |')
    (root/'ADAPT_AUDIT.md').write_text('\n'.join(lines)+'\n')
