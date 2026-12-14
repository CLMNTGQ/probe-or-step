"""Regenerate the feasibility tables and figure from the archive replay."""
import csv
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

TASK = dict(walk='Walking', push='Pushing')


def pair(x):
    return ' ± '.join(f'{100*v if abs(v)>1e-12 else 0.:.2f}' for v in x)


def table(out, heading, headers, rows):
    out.extend(['## '+heading, '', '| '+' | '.join(headers)+' |',
                '|---|'+'---:|'*(len(headers)-1)])
    out.extend('| '+' | '.join(map(str, row))+' |' for row in rows)
    out.append('')


def explain(root):
    """Partition empty intervals by a sufficient reason, with explicit precedence."""
    counts = defaultdict(Counter)
    with (root/'window_bounds.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            s = min(float(r['s_plus']), float(r['s_minus']))
            h = float(r['h0'])
            upper = float(r['U'])
            if int(r['perfect_nonempty']):
                reason = 'bit' if int(r['nonempty']) else 'perfect_only'
            elif h <= s:
                reason = 'direct'
            elif upper <= s:
                reason = 'probe'
            else:
                assert float(r['perfect_L']) >= upper > s
                reason = 'late'
            for name in ('pooled', r['family']):
                counts[r['split'], r['task'], name][reason] += 1
    return counts


def report(root, data):
    audit = json.loads((root/'window_audit.json').read_text())
    out = ['# When does access change a refusal into a purchase?', '',
           'Exploratory simulation · [Interpretation](WINDOW.md) · [Design](WINDOW_DESIGN.md) · [All curves](window_curves.csv.gz)', '',
           'Entries with ± give the mean and one descriptive standard error across starts. '
           'Percentages and points use a 0–100 scale. Families share starts. '
           'The two operating points are 1 cm for walking and 4.5 cm for pushing. '
           'All direct comparisons hold the initial movement fixed. A paid motion costs five points.', '',
           '![Validation curves](window.png)', '']
    counts = explain(root)
    decision, intervals, controls, methods, reference, causes = [], [], [], [], [], []
    for split in ('val', 'fit'):
        for task, title in TASK.items():
            for family, row in data[split][task].items():
                name = f'{title} · {split} · {family}'
                p, n = row['privileged'], row['contexts']
                c = counts[split, task, family]
                assert sum(c.values()) == n
                assert c['bit'] == row['any_window']
                assert c['perfect_only'] + c['bit'] == row['any_perfect']
                causes.append([name, n, c['direct'], c['probe'], c['late'], c['perfect_only'], c['bit']])
                count = lambda x: round(x*n)
                decision.append([name, row['starts'], n, pair(p['switch']), pair(p['perfect_switch']),
                                 pair(p['refuse']), pair(p['blind_buy']), pair(p['access_gain'])])
                intervals.append([name, n, count(p['switch'][0]), row['any_window'],
                                  count(row['max_switch']), count(p['perfect_switch'][0]),
                                  row['any_perfect'], count(row['max_perfect'])])
                pub = row['public']
                ctl = pub['controls']
                controls.append([name, *(pair(ctl[k]) for k in ('single','family','known','gain','over_single')),
                                 f"{ctl['nonoverlap'][0]*100:.1f}"])
                for key in ('local', 'frequency', 'cell'):
                    m = pub[key]
                    methods.append([name, key, *(pair(m[k]) for k in
                                   ('buy','switch','redirect','denied_net','net','access','sensor','motion'))])
                if family == 'pooled':
                    a = audit[task][split]
                    reference.append([name, a['distinct_radii'], *(f'{100*a[k]:.2f}' for k in
                                     ('same_bank_gain','paired_direct_gain')),
                                      ', '.join(k for k, v in row['checks'].items() if not v) or 'none'])
    table(out, 'Paired planner at the original goals',
          ['Task · split · family','Starts','Pairs','Switch %','Perfect switch %',
           'Refusal %','Buy blind %','Net access gain, pt'], decision)
    out += ['A switch, refusal with access and purchase without access partition the paired cases. '
            'The perfect column replaces only the sensor. Access gain includes improvements to paid moves '
            'that would also be chosen blind. See [full results](window.json) for direction counts as rates, '
            'unreachable cases and gain restricted to switches with the full denominator.', '']
    table(out, 'How many paired intervals can overlap?',
          ['Task · split · family','Pairs','Bit at goal','Bit ever','Bit max together',
           'Perfect at goal','Perfect ever','Perfect max together'], intervals)
    out += ['Ever counts nonempty intervals. Subtract from pairs for empty intervals. '
            'The maximum is over a single shared tolerance per row, computed separately for each channel. '
            'Family maxima need not coincide. No tolerance was selected from these curves.', '']
    table(out, 'Why is a purchase impossible at every tolerance?',
          ['Task · split · family','Pairs','Shared direct','Shared probe','Late direct',
           'Perfect only','Bit possible'], causes)
    out += ['Post hoc partition. Let s be the earliest radius at which either probe allows a successful '
            'continuation in each world. First count a shared direct continuation by s. Among the remaining '
            'pairs count a shared blind probe plan by s. For other empty perfect intervals the direct '
            'option first succeeds in either world only at or after a common plan already exists. '
            'The last two columns have a nonempty perfect interval. Only the last has a nonempty interval '
            'using the available bit. This ordering assigns ties once.', '']
    table(out, 'Direct decisions transferred from training',
          ['Task · split · family','Single %','Family %','Family + state %','Gain vs family, pt',
           'Gain vs single, pt','Disjoint optima %'], controls)
    out += ['Disjoint refers to the sets of training-optimal continuations across hidden states. '
            'The pooled check requires disjoint sets for both families. The prehistory is identical within '
            'each balanced pair, so pre-probe decoding is 50% by construction. Fit uses four held-out folds.', '']
    table(out, 'Additional direct diagnostics and design failures',
          ['Task · split · family','Radii checked','Reoptimized in family, pt',
           'Reoptimized per pair, pt','Failed checks at original goal'], reference)
    out += ['Both extra gains compare the optimum with and without the true state at the same information level '
            'on the evaluation bank. They are retrospective. Radii checked includes zero, distinct finite errors '
            'and no extra midpoints. Only the two pooled validation rows determine the development decision.', '']
    table(out, 'Rules based on public information at the original goals',
          ['Task · split · family','Rule','Buy %','Switch %','Redirect %','Denied, pt',
           'Allowed, pt','Access, pt','Sensor, pt','Motion, pt'], methods)
    out += ['Local uses four nearest histories. Frequency pools by public family and first command. Both use '
            'disjoint starts for fitting. Cell optimizes on the evaluated sample within those same public cells. '
            'It is an empirical reference. Sensor masks the reading after the same chosen movement. Motion '
            'changes the movement while the reading remains masked. Their sum equals Access before rounding. '
            'Errors condition on fitted rules and shared training data. They do not capture training variability.', '']
    (root/'WINDOW_TABLES.md').write_text('\n'.join(out), encoding='utf-8')


def figure(root, data):
    with gzip.open(root/'window_curves.csv.gz', 'rt', encoding='utf-8') as f:
        curve = [r for r in csv.DictReader(f) if r['split']=='val' and r['family']=='pooled']
    navy, blue, amber, line = '#142c43', '#006c86', '#ce5414', '#718395'
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.1), sharey=True)
    fig.subplots_adjust(left=.085, right=.97, top=.73, bottom=.22, wspace=.12)
    fig.text(.04,.92,'When does permission to read the sensor change the decision to move?',
             fontsize=17, weight='bold', color=navy)
    legend = [Line2D([], [], color=blue, lw=2.4), Line2D([], [], color=amber, lw=2.1),
              Line2D([], [], color=navy, lw=1.2, ls='--'), Line2D([], [], color=line, lw=1.4, ls=':')]
    fig.legend(legend, ['Available bit','Perfect reading','10% development criterion','Original tolerance'],
               ncol=4, frameon=False, loc='upper left', bbox_to_anchor=(.034,.90), fontsize=10)
    for ax, (task, title), right in zip(axes, TASK.items(), (2., 30.)):
        row = data['val'][task]['pooled']
        values = [r for r in curve if r['task'] == task]
        x = [100*float(r['radius_m']) for r in values]
        a = 100*row['anchor']
        ax.set_title(f"{title}     {row['starts']} starts  /  {row['contexts']} pairs", loc='left',
                     fontsize=12, color=navy, weight='bold', pad=9)
        ax.axhline(10, ls='--', color=navy, lw=1.1)
        ax.axvline(a, ls=':', color=line, lw=1.5)
        for k, c in [('perfect_switch', amber), ('switch', blue)]:
            y = [float(r[k])*100 for r in values]
            assert all(v==0 for t,v in zip(x,y) if t>=right) and y[-1]==0
            ax.step(x+[max(right,x[-1])], y+[0], where='post', lw=1.65, color=c)
            ax.scatter(a, 100*row['privileged'][k][0], color=c, edgecolors='white', s=45, zorder=5)
        ax.set_xlim(0,right)
        ax.set_ylim(-.2,13)
        ax.set_yticks(range(0,13,2))
        if task=='walk':
            ax.set_xticks([0,.5,1,1.5,2])
        ax.set_xlabel('Position tolerance (cm)', color=navy, labelpad=6)
        ax.spines[:].set_visible(False)
        ax.grid(axis='y', color='#dbe3ea', lw=.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6, colors=navy)
    axes[0].set_ylabel('Refusals converted to purchases\n(% of all pairs)', color=navy, labelpad=8)
    fig.text(.04,.043,'Simulation  /  Exposed validation starts, two families per start. '
             'The planner knows both possible worlds. The active world is hidden.', fontsize=9.6, color=navy)
    fig.savefig(root/'window.png', dpi=160, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    summary = json.loads((folder/'window.json').read_text())
    report(folder, summary)
    figure(folder, summary)
