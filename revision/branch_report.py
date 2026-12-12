"""Generate development tables and an effect decomposition from recorded scores."""
from pathlib import Path
import sys
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path('revision')
out = Path(sys.argv[1])
scores = json.loads((root/'branches.json').read_text())
grid = json.loads((root/'branch_check.json').read_text())
settings = json.loads((root/'consequences.json').read_text())
names = dict(keep='Keep',correct='Correct',probe='Extra movement',blind='Extra, sensor hidden',
             constant='Training-best fixed choice',ridge='Ridge selector',bayes='Discrete Bayesian selector',
             direct='Direct GRU',direct_aux='Direct GRU + embeddings',rollout='Rollout',
             jepa='Rollout + embeddings',masked='Same choices, extra sensor hidden',
             no_probe='Same scores, extra disabled',oracle='Hindsight over three branches',
             grid='Physics grid, no extra action')
def interval(v):
    x,l,h = v
    return f'{x:+.2f} [{l:+.2f}, {h:+.2f}]'


lines = ['# Three interventions in simulation','',
         'Net utility is 100 times success minus five points when taking the extra action. Differences are points with paired descriptive 95% intervals. Frequencies are percentages on shifted settings.','']
for task,title in [('walk','Walking'),('push','Pushing')]:
    record = scores[task]
    block = record['shift']
    lines += ['## '+title,'','| Controller | Familiar net | Shifted net | JEPA minus row, shifted | Keep | Correct | Extra |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for k,label in names.items():
        if k not in block['net']:
            continue
        vs = interval(block['versus'][k]) if k!='jepa' else '—'
        freq = ' | '.join(f'{100*t:.2f}' for t in block['metrics'][k]['frequencies']) if k in block['metrics'] else '— | — | —'
        lines.append(f"| {label} | {100*record['familiar']['net'][k]:.2f} | {100*block['net'][k]:.2f} | {vs} | {freq} |")
    lines += ['','| Shifted setting | Keep | Correct | Sensor hidden | Extra | JEPA |',
              '|---|---:|---:|---:|---:|---:|']
    values = settings[task]['settings']
    for j,key in enumerate(values[len(values)//2:]):
        row = [block['by_setting'][k][j] for k in ('keep','correct','blind','probe','jepa')]
        lines.append('| '+key+' | '+' | '.join(f'{100*v:.2f}' for v in row)+' |')
    lines += ['','| Comparison at fixed intervention | Familiar | Shifted |','|---|---:|---:|']
    for k,name in [('blind_minus_correct','Extra hidden minus correct'),('sensor','Extra informed minus hidden'),
                   ('probe_minus_correct','Extra informed minus correct')]:
        lines.append(f"| {name} | {interval(record['familiar'][k])} | {interval(block[k])} |")
    sel = block['selected_sensor']
    lines += ['',f"The JEPA selector used the extra action on {sel['count']:,} of {sel['total']:,} paired choices under shift. On those choices, the extra measurement changed the outcome in both directions. Rescued plans numbered {sel['rescued']} and spoiled plans numbered {sel['spoiled']}.",'']
lines += ['## Post hoc physical grid on pushing','',
          '| Split | No extra | Extra hidden | Extra informed | Sensor gain | Extra informed minus no extra |',
          '|---|---:|---:|---:|---:|---:|']
for label,q in grid.items():
    lines.append(f"| {label} | {100*q['no_extra']:.2f} | {100*q['raw'][0]-5:.2f} | {100*q['raw'][1]-5:.2f} | {interval(q['sensor_points'])} | {interval(q['probe_minus_no_extra'])} |")
lines += ['','| Shifted mass / friction | No extra | Hidden | Informed | Net gain |',
          '|---|---:|---:|---:|---:|']
q = grid['shift']
for key,base,(blind,extra) in zip(settings['push']['settings'][4:],q['no_extra_by_setting'],q['by_setting']):
    lines.append(f'| {key} | {100*base:.2f} | {100*blind-5:.2f} | {100*extra-5:.2f} | {100*(extra-base)-5:+.2f} |')
(out/'BRANCH_TABLES.md').write_text('\n'.join(lines)+'\n')

ink,gray,green,orange = '#162e44','#53697b','#00766e','#ba4617'
fig,(left,right) = plt.subplots(1,2,figsize=(11.5,4.9),gridspec_kw={'width_ratios':[1,1.15]})
fig.subplots_adjust(left=.115,right=.965,bottom=.22,top=.75,wspace=.50)
fig.text(.032,.907,'When does an extra movement pay?',weight='bold',size=18,color=ink)
fig.text(.032,.834,'Shifted simulation settings   /   Net utility per 100 starts   /   Five-point charge for an extra action',size=11,color=gray)
left.set_title('Three-way decision',size=12,weight='bold',color=ink,loc='left')
for i,(task,col) in enumerate([('walk',ink),('push',green)]):
    z=scores[task]['shift']['net']
    b=left.barh(np.arange(4)+.19*(2*i-1),[100*z[k] for k in ('keep','correct','probe','jepa')],.35,color=col)
    left.bar_label(b,fmt='%.1f',padding=3,fontsize=9,color=ink)
left.set_yticks(range(4),['Keep','Correct','Extra','JEPA selector'])
left.invert_yaxis()
left.set_xlim(0,79)
left.legend(['Walking','Pushing'],ncol=2,loc='upper center',bbox_to_anchor=(.5,-.105),frameon=False)
right.set_title('Pushing with exact physics · post hoc',size=12,weight='bold',color=ink,loc='left')
for j,(key,label,col) in enumerate([('blind_minus_no_extra','Hidden vs\nno extra',orange),
                                     ('sensor_points','Informed\nvs hidden',green),
                                     ('probe_minus_no_extra','Informed\nvs no extra',ink)]):
    x,lo,hi=q[key]
    right.errorbar(x,j,xerr=[[x-lo],[hi-x]],color=col,fmt='o',capsize=4,lw=2)
    right.text(x,j-.19,f'{x:+.2f}',ha='center',color=col,weight='bold',size=10)
right.set_yticks(range(3),['Hidden vs\nno extra','Informed\nvs hidden','Informed\nvs no extra'])
right.set_xlim(-8,12)
right.set_ylim(2.42,-.57)
right.axvline(0,color=gray,linewidth=.9)
right.set_xlabel('Net change in points with descriptive 95% interval',color=gray,size=9)
for ax in (left,right):
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6eb')
    ax.tick_params(length=0,colors=gray,pad=6)
    ax.spines[:].set_visible(False)
fig.text(.033,.045,'The extra action is identical in the hidden and informed conditions. Only the informed controller receives its sensor packet.',size=9,color=gray)
fig.savefig(out/'branches.png',dpi=150)
