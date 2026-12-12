"""Generate manuscript figure for the active-route study."""
from pathlib import Path
import json
import sys
import matplotlib.pyplot as plt
import numpy as np

root = Path(sys.argv[1])
data = json.loads((root/'summary.json').read_text())
fig, (a,b) = plt.subplots(1,2,figsize=(10,3.35),layout='constrained')
dark, blue, orange = '#243047','#16797a','#cf4d0b'
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)
    ax.set_axisbelow(True)
a.set_title('A   Roll frequency by local goal',loc='left',fontsize=11)
a.axvspan(8.5,16.5,color='#edf1f5')
for arm,label,color,marker in [('full','Labelled',blue,'o'),('latent_full','Latent',orange,'s')]:
    a.plot(range(1,17),data[arm]['by_block'],label=label,color=color,marker=marker,ms=4,lw=1.5)
a.set(xticks=range(1,17),xlim=(.5,16.5),ylim=(-.06,1.3),yticks=[0,.25,.5,.75,1],
      xlabel='Block (goals repeat from block 9)',ylabel='Fraction of 24 starts')
a.legend(loc='upper left',ncol=2,frameon=False,fontsize=9)
b.set_title('B   Utility gain over each control',loc='left',fontsize=11)
b.axvline(0,color=dark,lw=1,ls=':')
names = ['Walk only','Roll only','Uncertainty','Latest','One block','Blind forecast']
for i,k in enumerate(['walk','roll','uncertain','latest','myopic','blind']):
    for prefix,y,c in [('',5-i+.13,blue),('latent_',5-i-.13,orange)]:
        if prefix+k not in data:
            continue
        x,l,h = data[prefix+k]['vs_arm']
        b.errorbar(x,y,xerr=[[x-l],[h-x]],fmt='o' if not prefix else 's',color=c,ms=5,capsize=3)
b.set(yticks=range(6),yticklabels=names[::-1],ylim=(-.55,5.55),xlabel='Mean paired difference per block (95% interval)')
b.grid(axis='x',color='#e0e5ed')
fig.savefig(root/'route.pdf')
