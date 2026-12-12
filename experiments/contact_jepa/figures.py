"""Vector figures. All plotted numbers come from the archived summaries."""
from pathlib import Path
import sys
import json
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

root = Path(sys.argv[1])
ink, teal, orange, grey = '#172d44','#076c72','#bc4808','#56667a'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'font.size':10,'pdf.fonttype':42})


def architecture():
    fig,ax = plt.subplots(figsize=(11,4.35))
    fig.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,11),ylim=(0,4.35))
    ax.axis('off')

    def box(x,y,w,title,note,c=ink,bg='#f3f6f9'):
        ax.add_patch(FancyBboxPatch((x,y),w,.83,boxstyle='round,pad=0.005,rounding_size=0.065',
                                    edgecolor=c,lw=1,facecolor=bg))
        ax.text(x+w/2,y+.55,title,ha='center',va='center',weight='bold',color=c,fontsize=10.4)
        ax.text(x+w/2,y+.25,note,ha='center',va='center',fontsize=9.6,color=c)

    def arrow(x,y,x2,y2,c=ink,dash=False):
        ax.add_patch(FancyArrowPatch((x,y),(x2,y2),arrowstyle='-|>',mutation_scale=12,
                                      lw=1.2,color=c,linestyle='--' if dash else '-'))
    ax.text(.05,4.10,'PREDICT FROM ONE CONTACT',color=teal,weight='bold',fontsize=10)
    ax.text(10.87,4.10,'Fit and inference',ha='right',color=grey,fontsize=10)
    box(.05,2.95,2.1,'Observed packet','Pose + 31 sensors')
    box(2.62,2.95,2.15,'Online encoder','Pose, trace, gesture',teal,'#e7f5f4')
    box(5.26,2.95,2.25,'Action predictor','10 continuations',teal,'#e7f5f4')
    box(7.98,2.95,2.9,'Predicted embeddings','3 windows × 16 per action',teal,'#e7f5f4')
    for x,x2 in [(2.15,2.62),(4.77,5.26),(7.51,7.98)]:
        arrow(x,3.365,x2,3.365,teal)
    ax.text(.05,2.35,'FIT THE LATENT TARGET',color=orange,weight='bold',fontsize=10)
    box(.05,1.27,2.1,'Future poses','1.1, 1.6 and 2.2 s')
    box(2.62,1.27,2.15,'Target encoder','No gradient',orange,'#fff2e8')
    box(5.26,1.27,2.25,'Target embeddings','Per action and time',orange,'#fff2e8')
    box(7.98,1.27,2.9,'Prediction loss','Mean squared distance',orange,'#fff2e8')
    for x,x2 in [(2.15,2.62),(4.77,5.26),(7.51,7.98)]:
        arrow(x,1.685,x2,1.685,orange)
    arrow(3.1,2.95,3.1,2.10,orange,True)
    ax.text(3.28,2.50,'Moving average of pose encoder',va='center',color=orange,fontsize=9.5)
    arrow(9.43,2.95,9.43,2.10,teal)
    ax.axhline(.98,xmin=.005,xmax=.99,color='#becbd4',lw=.8)
    ax.text(.05,.64,'CONTROL',color=teal,weight='bold')
    ax.text(1.23,.64,'Compare predicted embeddings with four learned prototypes. Update the support belief.')
    ax.text(1.23,.25,'Choose a continuation now and replan the next gesture over up to six blocks.')
    fig.savefig(root/'architecture.pdf')
    plt.close(fig)


def performance():
    r = json.loads((root/'results.json').read_text())['contrasts']
    controls = json.loads((root/'controls.json').read_text())
    r['fixed'] = controls['jepa_minus_fixed']
    diag = json.loads((root/'diagnostics.json').read_text())['errors']
    fig,(a,b) = plt.subplots(1,2,figsize=(10.8,3.45),layout='constrained')
    for ax in (a,b):
        ax.spines[['top','right']].set_visible(False)
        ax.tick_params(labelsize=9,colors=ink)
        ax.set_axisbelow(True)
    a.set_title('A    Position readout error (mm)',loc='left',size=11,weight='bold')
    for j,(key,label,c,marker) in enumerate([('mean_only','Action mean',grey,'^'),
                                             ('direct','Direct',orange,'s'),('jepa','JEPA',teal,'o')]):
        m = np.array(diag[key]['mean'])
        x = np.arange(3)+.12*(j-1)
        lo,hi = np.array(diag[key]['ci']).T
        a.errorbar(x,m,yerr=[m-lo,hi-m],capsize=3,linewidth=1.5,color=c,marker=marker,
                   label=label,linestyle='none',markersize=5)
    a.set(xticks=range(3),xticklabels=['1.1','1.6','2.2'],xlabel='Window end from block start (s)',
          xlim=(-.48,2.48),ylim=(2.8,9.65))
    a.grid(axis='y',color='#dfe6ea')
    a.legend(frameon=False,loc='upper left',ncol=3,fontsize=9,columnspacing=1,handletextpad=.3)
    b.set_title('B    JEPA utility minus control',loc='left',size=11,weight='bold')
    b.axvline(0,color=ink,ls=':',lw=1)
    keys = ['vs_labelled','vs_direct','vs_linear','fixed','anticipation']
    for i,k in enumerate(keys):
        x = r[k]['mean']
        l,h = r[k]['ci95']
        b.errorbar(x,i,xerr=[[x-l],[h-x]],fmt='o',ms=5,color=teal if i==4 else ink,capsize=3)
    b.set(yticks=range(5),yticklabels=['Labelled Bayes','Direct','Linear','Fixed target','Blind JEPA'],
          ylim=(-.6,4.6),xlabel='Paired difference per block',xlim=(-.054,.031))
    b.grid(axis='x',color='#dfe6ea')
    fig.savefig(root/'comparison.pdf')


if __name__ == '__main__':
    architecture()
    performance()
