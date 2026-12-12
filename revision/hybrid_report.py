"""Generate development tables and the grid attribution plot."""
from pathlib import Path
import sys
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out = Path(sys.argv[1])
def read(k):
    return json.loads((out/(k+'.json')).read_text())
study,wide,cross = [read(k) for k in ('hybrid','hybrid_wide','hybrid_cross')]
names = dict(nominal='Coulomb',scalar='Fitted scalar',residual='Residual',jepa='Residual + JEPA',exact='Known law')
tags = dict(interior='Inside, calibrated drag',exterior='Outside, calibrated drag',
            strong='Outside, double drag',zero='Outside, zero drag')
def ci(a):
    x,lo,hi = a
    return f'{x:+.2f} [{lo:+.2f}, {hi:+.2f}]'
lines = ['# Hybrid development results','',
         'Net utility per 100 starts with a five-point pulse charge. Rates are percentages. Paired differences in points include descriptive 95% intervals. The known-law model still uses a finite prior.','']
rep = study['replication']
lines += ['## Fixed pulse with known physics', '',
          'Fresh noise on four reused settings. Intervals condition on those settings.', '',
          '| Contrast | Paired utility difference |', '|---|---:|',
          f"| Observe versus mask the same pulse | {ci(rep['sensor'])} |",
          f"| Masked pulse versus no pulse | {ci(rep['hidden'])} |",
          f"| Observed pulse versus no pulse | {ci(rep['net'])} |", '']
for tag,title in tags.items():
    c = study['cohorts'][tag]
    lines += ['## '+title,'','| Predictor | Distance RMSE (mm) | Never | Always | Selective | Probe rate | Same known-law continuations |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for k,name in names.items():
        m = c['models'][k]
        lines.append(f"| {name} | {c['rmse'][k]['mm']:.3f} | "+' | '.join(f'{100*m[v]:.2f}' for v in ['never','always','utility','rate','common'])+' |')
    lines += ['','| Hybrid minus comparator | Own continuations | Same known-law continuations |','|---|---:|---:|']
    for k,d in c['vs'].items():
        lines.append(f"| {names[k]} | {ci(d)} | {ci(c['common_vs'][k])} |")
    j = c['models']['jepa']
    lines += ['',f"Hybrid minus always {ci(j['over_always'])}. Hybrid minus never {ci(j['over_never'])}. Using the sensor on selected probes contributed {ci(j['selected_info'])} across all starts.",'',
              '### Post hoc range extension','',
              '| Predictor | Never | Always | Selective | Probe rate | Change from original grid |','|---|---:|---:|---:|---:|']
    for k,name in names.items():
        r = wide[tag]['results'][k]
        lines.append(f'| {name} | '+' | '.join(f'{100*r[v]:.2f}' for v in ['never','always','net','rate'])+' | '+ci(r['change'])+' |')
    lines += ['','### Post hoc crossed comparison','',
              'N and W mean the original and extended grids. The first letter selects the pulse decision and the second selects the subsequent commands.','',
              '| Predictor | NN | NW | WN | WW | Decision contribution | Continuation contribution |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for k,name in names.items():
        r = cross[tag][k]
        lines.append(f'| {name} | '+' | '.join(f'{x:.2f}' for x in r['cells'])+' | '+ci(r['choice'])+' | '+ci(r['continuation'])+' |')
    lines += ['']
(out/'HYBRID_TABLES.md').write_text('\n'.join(lines)+'\n')

ink,gray,green,orange = '#122e43','#53697b','#00766e','#b84918'
fig,(left,right) = plt.subplots(1,2,figsize=(11.8,4.6),gridspec_kw={'width_ratios':[1.18,1]})
fig.subplots_adjust(left=.15,right=.965,bottom=.245,top=.75,wspace=.50)
fig.text(.032,.908,'What improved when the planner considered more objects?',size=17,color=ink,weight='bold')
fig.text(.032,.829,'Simulated pushing   /   32 exterior mass–friction pairs   /   Calibrated drag   /   Post hoc diagnostic',size=11,color=gray)
left.set_title('Net utility per 100',loc='left',size=12,color=ink,weight='bold')
keys=['scalar','residual','jepa']
for i,col in enumerate([gray,green]):
    vals = [cross['exterior'][k]['cells'][3*i] for k in keys]
    bars = left.barh(np.arange(3)+.19*(2*i-1),vals,.35,color=col)
    left.bar_label(bars,fmt='%.2f',padding=3,size=9,color=ink)
left.set_yticks(range(3),[names[k] for k in keys])
left.set_xlim(0,112)
left.invert_yaxis()
left.legend(['Original grid','Extended grid'],loc='upper center',bbox_to_anchor=(.50,-.13),frameon=False,ncol=2)
right.set_title('Hybrid gain in points',loc='left',size=12,color=ink,weight='bold')
for i,(k,col) in enumerate([('choice',orange),('continuation',green)]):
    x,lo,hi=cross['exterior']['jepa'][k]
    right.errorbar(x,i,xerr=[[x-lo],[hi-x]],color=col,fmt='o',capsize=4,lw=2)
    right.text(x,i-.17,f'{x:+.2f}',ha='center',color=col,size=10,weight='bold')
right.set_yticks([0,1],['Whether\nto probe','Subsequent\ncommands'])
right.set_xlim(-2,50)
right.axvline(0,color=gray,lw=.8)
right.set_ylim(1.55,-.58)
right.set_xlabel('Paired descriptive 95% intervals',size=9,color=gray,labelpad=9)
for ax in (left,right):
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6eb')
    ax.tick_params(length=0,colors=gray,pad=6)
    ax.spines[:].set_visible(False)
fig.text(.033,.042,'No retraining. The two components average both orders of switching the decision and the continuation policies.',color=gray,size=9)
fig.savefig(out/'hybrid.png',dpi=150)
