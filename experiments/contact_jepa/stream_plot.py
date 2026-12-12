"""Generate the JEPA-only paired comparison in section 17."""
from pathlib import Path
import sys
import json
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedLocator,FixedFormatter,NullLocator

root = Path(sys.argv[1])
read = lambda name:json.loads((root/(name+'.json')).read_text())
mse = read('adapt')['mse']
mse['mean'] = read('stream-checks')['mean']
diff = read('stream-results')['paired']
ink,teal,orange,grey = '#172d44','#076c72','#bc4808','#56667a'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'font.size':10,'pdf.fonttype':42})
fig,(a,b) = plt.subplots(1,2,figsize=(11,3.2),layout='constrained',gridspec_kw={'width_ratios':[1.14,1]})
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9,colors=ink)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe6ea')


def point(ax,row,metric,color):
    x = metric['mean']
    l,h = metric['ci95']
    ax.errorbar(x,row,xerr=[[x-l],[h-x]],fmt='o',ms=5,color=color,capsize=3)
    return x,h


a.set_title('A   Prediction on unseen trajectories',loc='left',size=11,weight='bold')
a.set_xscale('log')
for y,k,c in [(3,'original',grey),(2,'normalized',ink),(1,'mean',grey),(0,'adapted',teal)]:
    x,h = point(a,y,mse[k],c)
    a.text(h*1.12,y,f'{x:.3f}',va='center',color=c,fontsize=9)
a.set(ylim=(-.6,3.6),yticks=range(4),yticklabels=['Adapted','Action mean','Normalized','Original'],
      xlabel='Latent mean squared error (log scale)',xlim=(.45,39))
a.xaxis.set_major_locator(FixedLocator([.5,1,2,5,10,20]))
a.xaxis.set_major_formatter(FixedFormatter(['0.5','1','2','5','10','20']))
a.xaxis.set_minor_locator(NullLocator())
b.set_title('B   Adapted JEPA in closed loop',loc='left',size=11,weight='bold')
b.axvline(0,color=ink,linestyle=':',lw=1)
for y,k in enumerate(['blind','normalized','original']):
    point(b,y,diff['adapted_minus_'+k],orange if k=='blind' else teal)
b.set(ylim=(-.5,2.5),yticks=range(3),yticklabels=['Blind forecast','Normalized','Original'],
      xlabel='Utility gain per block',xlim=(-.018,.107))
fig.savefig(root/'stream.pdf')
