"""Generate all summary tables and the comparison plot without retyping values."""
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path('revision')
out = Path(sys.argv[1])
scores = json.loads((root/'feedback.json').read_text())
check = json.loads((root/'feedback_check.json').read_text())
names = dict(keep='Original plan',error='Prediction error',obs='Observation only',state='Forecast only',
             mismatch='Mismatched sensor',zero='Zero error',gru='Direct GRU',table='Action table',
             ridge0='Ridge before',ridge='Ridge after',filter0='Discrete filter before',
             filter='Discrete filter after',grid0='Physics grid before',grid='Physics grid after')
lines = ['# One feedback update in simulation','',
         'All controllers keep the same first action per fit and start. Before and after refer to availability of the response to that action. Rescue and spoil rates use all shifted choices as denominator.','']

def interval(v):
    x,l,h = v
    return f'{x:+.2f} [{l:+.2f}, {h:+.2f}]'


for task,title in [('walk','Walking'),('push','Pushing')]:
    record = scores[task]
    block = record['shift']
    lines += ['## '+title,'','| Controller | Familiar (%) | Shifted (%) | Rescued (%) | Spoiled (%) | No correction after two (%) | Changed plan (%) |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for k,label in names.items():
        if k not in block['means']:
            continue
        row = block['means'][k]
        values = [record['familiar']['means'][k]['success']]+[row[col] for col in ('success','rescued','spoiled','lost2','changed')]
        lines.append('| '+label+' | '+' | '.join(f'{100*v:.2f}' for v in values)+' |')
    lines += ['','### Differences in success, points and descriptive 95% intervals','',
              '| Prediction error minus comparator | Familiar | Shifted |','|---|---:|---:|']
    for k,v in block['error_minus'].items():
        lines.append(f"| {names[k]} | {interval(record['familiar']['error_minus'][k])} | {interval(v)} |")
    lines += ['','| Response gain using the same controller | Familiar | Shifted |','|---|---:|---:|']
    for k,v in block['response_gain'].items():
        lines.append(f"| {names[k].removesuffix(' after')} | {interval(record['familiar']['response_gain'][k])} | {interval(v)} |")
    lines += ['','### Shifted settings','']
    keys = ['keep','error','table','gru','filter']+(['grid'] if task=='push' else [])
    lines += ['| Setting | Feasible (%) | '+' | '.join(names[k] for k in keys)+' |','|---|'+'---:|'*(len(keys)+1)]
    for j,setting in enumerate(record['settings'][len(record['settings'])//2:]):
        values = [block['oracle_by_setting'][j]]+[block['means'][k]['by_setting'][j] for k in keys]
        lines.append('| '+setting+' | '+' | '.join(f'{100*v:.2f}' for v in values)+' |')
    row = check[task]['shift']
    lines += ['',f"Among {row['total']:,} paired choices, {row['correctable']:,} failed despite a feasible suffix. The error update changed {row['switched']:,} of those, rescued {row['rescued']:,} and spoiled {row['spoiled']:,} initial successes.",
              '',f"Post hoc mean within-setting AUROC was {row['mean_auc']:.3f} over {row['cells']} of {5*len(row['auc_by_setting_fit'])} setting-by-fit cells.",'']
(out/'FEEDBACK_TABLES.md').write_text('\n'.join(lines)+'\n')

fig,axes = plt.subplots(1,2,figsize=(11,4.7))
fig.subplots_adjust(left=.18,right=.93,bottom=.21,top=.75,wspace=.50)
ink,gray,green,orange = '#142f43','#526879','#05786d','#c14c18'
fig.text(.038,.90,'Can the last two commands rescue the plan?',weight='bold',size=18,color=ink)
fig.text(.038,.823,'Success on shifted simulation settings (%)   /   Identical first command for every controller',size=11,color=gray)
for ax,t,title in zip(axes,['walk','push'],['Walking','Pushing']):
    rows = scores[t]['shift']['means']
    keys = ['keep','error','gru','table','filter']+(['grid'] if t=='push' else [])
    y = np.arange(len(keys))
    bars = ax.barh(y,[100*rows[k]['success'] for k in keys],.6,
                   color=[gray,orange,ink,ink,green,green][:len(keys)])
    ax.bar_label(bars,fmt='%.1f',padding=4,fontsize=10,color=ink)
    ax.set_yticks(y,[names[k].removesuffix(' after') for k in keys])
    ax.set_xlim(0,105)
    ax.set_xticks(range(0,101,25))
    ax.set_ylim(5.5,-.5)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6eb')
    ax.tick_params(length=0,colors=gray,pad=6)
    ax.spines[:].set_visible(False)
    ax.set_title(title,loc='left',size=13,color=ink,weight='bold')
fig.text(.038,.068,'Five paired fits. Walking uses 32 starts, pushing uses 512 noise draws. The physics grid has access to the exact pulse equations.',size=9,color=gray)
fig.savefig(out/'feedback.png',dpi=150)
