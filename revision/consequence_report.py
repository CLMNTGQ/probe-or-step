"""Generate development tables and figure from the two result records."""
from pathlib import Path
import sys
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path('revision')
out = Path(sys.argv[1])
a = json.loads((root/'consequences.json').read_text())
d = json.loads((root/'consequence_diagnostic.json').read_text())
names = dict(constant='Fixed table',filter='Discrete filter',last='Last sample ridge',
             rms='Log RMS ridge',ridge='Full input ridge',direct='Direct GRU',
             direct_aux='Direct GRU + embeddings',recurrent='Rollout',jepa='Rollout + embeddings')
lines = ['# Consequence forecasts in simulation','',
         'Exploratory development. Brier scores are losses. Lost means no successful suffix exists after two commands of the selected plan. Success is measured on the entire selected plan.','']
for task,title in [('walk','Walking'),('push','Pushing')]:
    b = a[task]
    lines += ['## '+title,'','| Model | Familiar success (%) | Shifted Brier 1 | Brier 2 | Brier 3 | Lost (%) | Shifted success (%) |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for key,name in names.items():
        if key not in b['shift']['means']:
            continue
        row = b['shift']['means'][key]
        s = 100*b['familiar']['means'][key]['success']
        lines.append(f"| {name} | {s:.2f} | {row['brier1']:.5f} | {row['brier2']:.5f} | {row['brier3']:.5f} | {100*row['lost2']:.2f} | {100*row['success']:.2f} |")
    lines += ['','### Shifted rollout with embeddings minus comparator','',
              'Mean with descriptive 95% interval. Negative loss differences and positive success differences favor the embedding rollout.','',
              '| Comparator | Brier 2 | Brier 3 | Success (points) |','|---|---:|---:|---:|']
    for key,row in b['shift']['differences'].items():
        def interval(field):
            x,l,h = np.array(row[field])*(100 if field=='success' else 1)
            return f'{x:+.4f} [{l:+.4f}, {h:+.4f}]'
        lines.append(f"| {names[key]} | {interval('brier2')} | {interval('brier3')} | {interval('success')} |")
    lines += ['','### Success by physical setting (%)','',
              '| Setting | Split | Any feasible sequence | Fixed | Filter | Direct GRU | Rollout | Rollout + embeddings |',
              '|---|---|---:|---:|---:|---:|---:|---:|']
    for i,setting in enumerate(b['settings']):
        split = 'Familiar' if i<len(b['settings'])//2 else 'Shifted'
        v = [b['attainable'][i]]+[b['by_setting'][m][i][-1] for m in ['constant','filter','direct','recurrent','jepa']]
        lines.append(f'| {setting} | {split} | '+' | '.join(f'{100*t:.2f}' for t in v)+' |')
    lines += ['']
lines += ['## Post hoc sensitivity','',
          '| Pulse physics grid | Prior range | Brier 2 | Brier 3 | Shifted success (%) |',
          '|---|---|---:|---:|---:|']
for label,item in d['push'].items():
    bins,extra = label.split('_')
    prior = 'Expanded' if float(extra) else 'Training bounds'
    row = item['shift']
    lines.append(f"| {bins} × {bins} | {prior} | {row['brier2']:.5f} | {row['brier3']:.5f} | {100*row['success']:.2f} |")
lines += ['','| Walking floor (s) | Predicted top success (%) | Actual (%) | Lost after two (%) | First successful rank when feasible | Modal choice (%) |',
          '|---|---:|---:|---:|---:|---:|']
for setting,row in zip(a['walk']['settings'],d['walk']['by_setting']['jepa']):
    lines.append(f'| {setting} | '+' | '.join(f'{v*factor:.2f}' for v,factor in zip(row,[100,100,100,1,100]))+' |')
(out/'CONSEQUENCE_TABLES.md').write_text('\n'.join(lines)+'\n')

fig,(left,right) = plt.subplots(1,2,figsize=(11,4.7))
dark,teal,orange,slate = '#172d45','#06796f','#c24b15','#52667a'
fig.subplots_adjust(left=.07,right=.97,bottom=.22,top=.75,wspace=.27)
fig.text(.065,.91,'Which three-command plan succeeds?',fontsize=18,weight='bold',color=dark)
fig.text(.065,.84,'Exploratory simulation   /   Selected-plan success (%)   /   Five neural fits',color=slate,fontsize=11)
for ax in (left,right):
    ax.set_ylim(0,110)
    ax.set_yticks(range(0,101,25))
    ax.set_axisbelow(True)
    ax.yaxis.grid(color='#e0e6ea')
    ax.tick_params(length=0,colors=slate,pad=6)
    ax.spines[:].set_visible(False)
def bars(ax,x,h,width,color):
    rects=ax.bar(x,h,width,color=color)
    ax.bar_label(rects,fmt='%.1f',padding=3,fontsize=9,color=dark)
z=100*np.array(d['walk']['by_setting']['jepa'])
left.set_title('Walking   /   JEPA-style rollout',loc='left',size=12,color=dark,weight='bold')
for i,col in enumerate([slate,orange]):
    bars(left,np.arange(4)+.19*(2*i-1),z[:,i],.36,col)
left.set_xticks(range(4),['20 ms','65 ms','35 ms','80 ms'])
left.legend(['Predicted','Observed'],ncol=2,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.13))
left.axvline(1.5,color='#a5b1bd',ls='--',linewidth=1)
right.set_title('Pushing   /   Shifted settings',loc='left',size=12,color=dark,weight='bold')
v=[a['push']['shift']['means'][k]['success'] for k in ['filter','direct','recurrent','jepa']]
v.append(d['push']['81_0.0']['shift']['success'])
bars(right,np.arange(5),np.array(v)*100,.68,[slate,slate,slate,orange,teal])
right.set_xticks(range(5),['Discrete\nfilter','Direct\nGRU','Rollout','Rollout\n+ JEPA','Physics\ngrid*'],fontsize=9)
fig.text(.555,.076,'* Post hoc, exact pulse equations, training bounds.',fontsize=9,color=slate)
fig.text(.07,.025,'Walking settings to the right of the dashed line were absent from training. All settings are fixed.',fontsize=9,color=slate)
fig.savefig(out/'consequences.png',dpi=150)
