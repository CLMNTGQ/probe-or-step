"""Fit on 24 resets, evaluate paired counterfactuals on 16 disjoint resets."""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

NAMES = ["Walk", "Roll +10°", "Roll −10°"]
COLORS = ["#32475b", "#098579", "#c0692f"]


def analyze(data, out):
    with np.load(data / '14000.npz') as first:
        keys = first.files
    arrays = {key: [] for key in keys}
    for seed in range(14000, 14040):
        with np.load(data / f'{seed}.npz') as raw:
            for key in keys:
                arrays[key].append(raw[key])
    dwell, up, obs, load = (np.array(arrays[k]) for k in ('dwell','up','obs','normal'))
    angle = dwell[..., 2] - np.deg2rad(25)
    success = ((np.linalg.norm(dwell[..., :2]-[.15,.04], axis=-1).max(-1)<=.04)
               & (np.abs(np.arctan2(np.sin(angle),np.cos(angle))).max(-1)<=np.deg2rad(10))
               & (up>=.5))
    choice = success[:24].mean(0).argmax(-1)
    fixed = success[:24].mean((0,1)).argmax(-1)
    returns = np.take_along_axis(success[:24].mean(0), choice[...,None], -1)[...,0]
    roll = 1 + returns[:,1:].argmax(-1)
    rows = []
    for g,name in enumerate(NAMES):
        x = np.log(np.maximum(1e-8,np.sqrt((obs[:,:,g,-20:]**2).mean(-2))))
        estimator = make_pipeline(StandardScaler(),LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto'))
        estimator.fit(x[:24].reshape(48,-1), np.tile([0,1],24))
        pred = estimator.predict(x[24:].reshape(32,-1)).reshape(16,2)
        for i in range(16):
            for s,tau in enumerate([20,65]):
                branch = success[24+i,s,g]
                rows.append(dict(seed=14024+i,support=tau,gesture=name,
                                 inferred_support=[20,65][pred[i,s]], fixed_action=fixed[g],
                                 informed_action=choice[s,g], sensor_action=choice[pred[i,s],g],
                                 fixed=int(branch[fixed[g]]),sensor=int(branch[choice[pred[i,s],g]]),
                                 informed=int(branch[choice[s,g]]),selected_roll=int(g==roll[s])))
    df=pd.DataFrame(rows)
    df.to_csv(out/'decisions.csv',index=False)
    print(df.groupby(['support','gesture'])[['fixed','sensor','informed']].sum())
    print('choices',choice,'fixed',fixed,'roll',roll)
    print('correct',df.assign(correct=df.support==df.inferred_support).groupby('gesture').correct.sum())
    # Shares only on ticks with contact for both branches.
    forces=load[24:].sum(-1)
    share=np.divide(load[24:,...,0],forces,out=np.full_like(forces,np.nan),where=forces>1e-8)
    delta=100*(share[:,:,:3]-share[:,:,3:4])
    xaxis=np.arange(1,26)*.02
    fig,ax=plt.subplots(1,3,figsize=(11,3.55),layout='constrained')
    for g,name in enumerate(NAMES):
        ax[0].plot(xaxis,np.nanmean(delta[:,:,g],axis=(0,1)),color=COLORS[g],label=name)
    ax[0].axhline(0,color='gray',lw=.6)
    ax[0].set(xlabel='First movement (s)',ylabel='Left-foot load share vs. zero (pp)',title='A   Physical response')
    ax[0].legend(frameon=False,fontsize=8)
    for s,tau in enumerate([20,65]):
        idx=np.arange(3)+(.17 if s else -.17)
        sub=df[df.support==tau].groupby('gesture').informed.sum().reindex(NAMES)
        ax[2].bar(idx,sub,width=.32,color=['#527998','#b88352'][s],label=f'{tau} ms')
    counts=df.assign(correct=df.support==df.inferred_support).groupby('gesture').correct.sum().reindex(NAMES)
    ax[1].bar(np.arange(3),counts,color=COLORS)
    ax[1].axhline(16,color='gray',ls=':',label='Chance')
    ax[1].set(ylabel='Correct support labels / 32',ylim=(0,34),title='B   Onboard observations')
    ax[1].legend(frameon=False,fontsize=8)
    ax[2].set(ylabel='Successful starts / 16',ylim=(0,17),title='C   Support-informed continuation')
    ax[2].legend(frameon=False,fontsize=8)
    for a in ax[1:]:
        a.set_xticks(np.arange(3),NAMES,fontsize=9)
    for a in ax:
        a.spines[['top','right']].set_visible(False)
    fig.savefig(out/'results.pdf')
    fig.savefig(out/'results.png',dpi=180)
    pd.DataFrame({'time_s':xaxis,**{n:np.nanmean(delta[:,:,g],axis=(0,1)) for g,n in enumerate(NAMES)}}).to_csv(out/'load-traces.csv',index=False)
    print('RMS paired share pp',np.nanmean(np.sqrt(np.nanmean(delta**2,axis=-1)),axis=(0,1)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    analyze(a.data,a.out)
