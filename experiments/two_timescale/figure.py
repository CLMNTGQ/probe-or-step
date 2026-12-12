"""Generate the paired diagnostic figure from archived results."""
import json
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path(sys.argv[1])
p = json.loads((root/'push.json').read_text())['cases']
d = json.loads((root/'delay.json').read_text())
fig, axes = plt.subplots(1, 3, figsize=(11, 3.25), layout='constrained')
dark, blue, orange = '#243047', '#16797a', '#cf4d0b'
for ax in axes:
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', color='#e0e5ed')
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9)
a, b, c = axes
t = np.arange(1, 9)
for ax in (a, b):
    ax.axvline(4.5, color=dark, lw=1, ls=':')
    ax.set(xticks=t, xlabel='Push number')
for key, label, color in zip(('slow', 'latest', 'adaptive'), ('Slow', 'Latest', 'Adaptive'), (dark, blue, orange)):
    y = p['replace'][key]['mae']
    a.plot(t, 1000*np.array(y['mean']), 'o-', ms=4, color=color, label=label)
    a.fill_between(t, *np.array(y['ci95']).T*1000, alpha=.12, color=color)
a.set_title('A   Displacement error (mm)', loc='left', fontsize=11)
a.set_ylim(0, 34)
for key, label, color in [('stable', 'Stable', blue), ('replace', 'Replacement', orange)]:
    y = p[key]['adaptive']['gate']
    b.plot(t[1:], y['mean'][1:], 'o-', ms=4, color=color, label=label)
    b.fill_between(t[1:], *np.array(y['ci95'])[1:].T, alpha=.12, color=color)
b.set_title('B   Weight on new contact', loc='left', fontsize=11)
b.set_ylim(.32, .76)
b.set_xticks(t[1:])
for ax in (a, b):
    ax.legend(frameon=False, loc='upper center', ncol=3, fontsize=8, columnspacing=.7, handlelength=1.3)
c.axhline(0, color=dark, lw=1)
for j, (key, label, color) in enumerate([('linear','Linear',dark), ('exponential','Exponential',orange)]):
    cases = d[key]['cases'][::2][::-1]
    c.bar(np.arange(3)+.32*(j-.5), [r['estimate'] for r in cases], width=.31, color=color, label=label)
c.scatter(np.arange(3), [r['analytic'] for r in cases], color=blue, marker='D', s=28, label='Analytic', zorder=4)
c.set(xticks=np.arange(3), xticklabels=['0.5', '0.8', '1.0'], xlabel='Retention per 4 s', ylim=(-.05, .32))
c.set_title('C   Net test value at 8 s', loc='left', fontsize=11)
c.legend(frameon=False, fontsize=8)
fig.savefig(root/'revision.pdf')
