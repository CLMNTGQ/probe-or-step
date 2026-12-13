"""Generate tables and figure from the scored archive."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

folder = Path(sys.argv[1])
data = json.loads((folder/'adapt.json').read_text())
cases = dict(unfamiliar=data['unfamiliar'], **data['cases'])
titles = dict(unfamiliar='Two unfamiliar laws, equally weighted', stable='Calibration law',
              linear='Stronger linear drag', quadratic='Quadratic drag', directional='Weaker reverse actuation')
labels = dict(narrow='Physics, narrow range', fixed='Physics, fixed drag',
              bayes='Physics, adaptive', plain_fixed='Learned, fixed drag',
              plain='Learned, adaptive', jepa_fixed='JEPA loss, fixed drag', jepa='JEPA loss, adaptive')


def ci(values):
    mean, lo, hi = values
    return f'{mean:+.2f} [{lo:+.2f}, {hi:+.2f}]'


lines = ['# Online adaptation in simulated pushing', '',
         '[Plan and interpretation](ADAPT.md) · [Estimates](adapt.json) · [Archived branches](adapt.npz)', '',
         'Exploratory development. Utilities per 100 starts charge five points per optional pulse. '
         'Paired differences in points include descriptive 95% intervals. Each comparison uses 48 physical pairs, '
         'eight noise sequences per pair and five fits. The two unfamiliar laws share all these draws.', '',
         '![Paired contrasts for adaptive JEPA](adapt.png)', '',
         '## Which gains survive the controls?', '',
         '| Condition | Versus adaptive Bayes | Versus no embedding loss | Versus fixed drag | Purchase only, Bayesian continuations |',
         '|---|---:|---:|---:|---:|']
for tag, case in cases.items():
    comp = [ci(case['methods'][k]['jepa_gap']) for k in ('bayes', 'plain', 'jepa_fixed')]
    lines.append('| '+titles[tag]+' | '+' | '.join(comp+[ci(case['versus_bayes']['fixed_reader'])])+' |')

matched = data['matched']
lines += ['', '## Directional observability control', '',
          f"Of {matched['total']} paired fit–object–noise histories, {matched['n']} "
          f"({matched['share']:.2f}%) contained no reverse command before the purchase. "
          "The positive probe also produces identical packets in both worlds. "
          "The following results condition on this subset and grant the oracle the mass and friction.", '',
          '| Quantity | Value |', '|---|---:|']
for k, name in [('common_skip', 'Common successful plan without probing (%)'),
                ('common_probe', 'Common successful plan with probing (%)'),
                ('aware', 'Oracle given the law'), ('blind', 'Oracle given only equal prior odds'),
                ('gap', 'Value of revealing the law (points)'), ('conflict', 'Histories with strict loss (%)')]:
    lines.append(f'| {name} | {matched[k]:.3f} |')
for tag, case in cases.items():
    rows = case['methods']
    j = rows['jepa']
    lines += ['', '## '+titles[tag], '',
              '| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for k, label in labels.items():
        lines.append('| '+label+' | '+' | '.join(f'{rows[k][v]:.2f}' for v in
                      ('success', 'take', 'never', 'always', 'net', 'large'))+' |')
    lines += ['', 'The larger budget uses only the first 12 pairs and four draws per fit. '
              f"Within that subset the adaptive JEPA minus adaptive Bayes gap is {case['large_gap']:+.2f} points.", '',
              '| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |',
              '|---|---:|---:|---:|---:|']
    for k in ('bayes', 'plain', 'jepa'):
        v = rows[k]
        a, b = v['rmse_mm']
        lines.append(f"| {labels[k]} | {v['auc']:.3f} | {a:.2f} | {b:.2f} | {ci(v['sensor'])} |")
    lines += ['', 'Displacement errors cover every ordinary action, with optional feedback simulated for all starts. '
              'The sensor contribution compares observed and masked pulses at matched motion on selected actions, '
              'averaged across all starts. The stable AUROC is a self-comparison.', '',
              f"Adaptive JEPA minus never {ci(j['over_never'])}. Adaptive JEPA minus always {ci(j['over_always'])}.", '',
              '| Change | Total | Decision share | Continuation share |',
              '|---|---:|---:|---:|']
    switches = dict(**case['changes'], versus=case['versus_bayes'])
    for k, label in [('fixed', 'Expand physics range'), ('bayes', 'Adapt physics'),
                     ('plain', 'Adapt learned model'), ('jepa', 'Adapt JEPA model'),
                     ('versus', 'Adaptive Bayes to adaptive JEPA')]:
        lines.append('| '+label+' | '+' | '.join(ci(switches[k][f]) for f in
                     ('delta', 'choice', 'continuation'))+' |')
    failed = [k for k, passed in case['checks'].items() if not passed]
    lines += ['', 'Missed criteria ('+('evaluated' if tag in ('quadratic', 'directional') else 'diagnostic only')+
              ') — '+(', '.join(failed) if failed else 'none')+'.']
lines += ['', 'Each share averages the two orders of exchanging the purchase rule and the continuation rule. '
          'The purchase-only column at the top instead fixes Bayesian continuations. '
          'Only the two prespecified unfamiliar laws individually determine advancement.', '']
(folder/'ADAPT_TABLES.md').write_text('\n'.join(lines))

ink, teal, ochre, slate = '#112f43', '#006e67', '#a34316', '#53697b'
fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.7))
fig.subplots_adjust(left=.215, right=.962, top=.73, bottom=.22, wspace=.28)
fig.text(.032, .9, 'What does the embedding loss add to adaptive control?', fontsize=17,
         weight='bold', color=ink)
fig.text(.032, .82, 'Simulated pushing   /   Net utility difference per 100 starts   /   Paired 95% descriptive intervals',
         color=slate, fontsize=11)
order = ['unfamiliar', 'quadratic', 'directional', 'linear', 'stable']
for ax, comp, heading, color in zip(axes, ['bayes', 'plain'],
        ['Against adaptive Bayes', 'Against the same model without JEPA'], [teal, ochre]):
    ax.axvline(0, c=slate, lw=1.1)
    for i, t in enumerate(order):
        m, l, h = cases[t]['methods'][comp]['jepa_gap']
        ax.errorbar(m, -i, xerr=[[m-l], [h-m]], color=color, capsize=3, fmt='o', lw=2, ms=6)
        ax.text(m, -i+.19, f'{m:+.2f}', color=color, fontsize=9, ha='center', weight='bold')
    ax.set_title(heading, fontsize=11, loc='left', weight='bold', color=ink, pad=9)
    ax.set_yticks(-np.arange(5), ['Unfamiliar laws', 'Quadratic drag', 'Weaker reverse', 'Stronger drag', 'Calibration']
                  if comp == 'bayes' else ['']*5)
    ax.set(xlim=(-1.5, 5.5), ylim=(-4.48, .6), xticks=range(-1, 6))
    ax.axhline(-.5, color='#d7e2e8', lw=1.)
    ax.tick_params(length=0, colors=slate, labelsize=10, pad=6)
    ax.spines[:].set_visible(False)
fig.text(.032, .064, 'Positive favors the adaptive JEPA model. The first row averages quadratic drag and weaker reverse actuation.',
         color=slate, fontsize=10)
fig.savefig(folder/'adapt.png', dpi=150)
