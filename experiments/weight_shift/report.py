"""Audit held-out successes from raw poses and draw the paired mechanical/decision results."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parents[2]/'research/weight-shift'
GESTURES=['walk','pivot','lateral','zero']
COLORS=['#487ab1','#be612d','#23796f','#8a9093']


def report(data):
    df=pd.read_csv(OUT/'test-decisions.csv')
    raw_forces=[]
    for seed,rows in df.groupby('seed'):
        with np.load(data/f'{seed}.npz') as raw:
            pos=raw['dwell']
            ok=((np.hypot(pos[...,0]-.15,pos[...,1]-.04)<=.04).all(-1)
                &(abs((np.rad2deg(pos[...,2])-25+180)%360-180)<=10).all(-1)&(raw['up']>=.5))
            for r in rows.itertuples():
                ix=GESTURES.index(r.first);s=int(r.support==65)
                assert r.success==ok[s,ix,r.action]
                for b,g in enumerate(GESTURES[:3]):
                    assert getattr(r,g)==ok[s,b,getattr(r,g+'_action')]
            force=raw['normal']
            summed=force.sum(-1)
            raw_forces.append(np.divide(force[...,0],summed,out=np.full_like(summed,np.nan),where=summed>1e-8))
    raw_forces=np.array(raw_forces)
    contrast=[]
    for (model,channel),g in df.groupby(['model','channel']):
        a=g[g.anticipate==1].set_index(['seed','support']).sort_index()
        p=g[g.anticipate==0].set_index(['seed','support']).sort_index()
        contrast.append(dict(model=model,channel=channel,win=int((a.success>p.success).sum()),
            loss=int((a.success<p.success).sum()),tie=int((a.success==p.success).sum()),
            first_changed=int((a['first']!=p['first']).sum())))
    pd.DataFrame(contrast).to_csv(OUT/'discordance.csv',index=False)
    m=pd.read_csv(OUT/'test-mechanics.csv')
    fig,ax=plt.subplots(1,3,figsize=(10,3.35),layout='constrained')
    for b,g in enumerate(GESTURES[:3]):
        delta=(raw_forces[:,:,b]-raw_forces[:,:,3])*100
        ax[0].plot(np.arange(1,26)*.02,np.nanmean(delta,axis=(0,1)),color=COLORS[b],label=g.capitalize())
    ax[0].axhline(0,color='#888',lw=.6)
    ax[0].set(xlabel='First movement (s)',ylabel='Left-foot load share\nminus zero command (pp)',title='A   Paired contact traces')
    ax[0].legend(frameon=False,fontsize=8)
    means=m.groupby('gesture').travel_cm.mean()
    ax[1].bar(np.arange(4),means[GESTURES],color=COLORS)
    ax[1].set(xticks=range(4),xticklabels=['Walk','Pivot','Lateral','Zero'],ylabel='Trunk displacement (cm)',title='B   After 0.5 s')
    sel=df[(df.model=='latent')&(df.channel=='masked')]
    for j in (0,1):
        block=sel[sel.anticipate==j]
        ax[2].bar(np.arange(3)+j*.34-.17,[100*(block['first']==g).mean() for g in GESTURES[:3]],width=.32,
                  label=['Commit forecast','Adaptive forecast'][j],color=['#879198','#20766e'][j])
    ax[2].set(xticks=range(3),xticklabels=['Walk','Pivot','Lateral'],ylim=(0,124),ylabel='First choices (%)',title='C   Masked prior')
    ax[2].legend(frameon=False,fontsize=7)
    for axis in ax:
        axis.spines[['top','right']].set_visible(False);axis.tick_params(labelsize=8);axis.title.set_fontsize(10)
    for ext in ['pdf','svg']:fig.savefig(OUT/f'gesture-test.{ext}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=Path,required=True)
    report(p.parse_args().data)
