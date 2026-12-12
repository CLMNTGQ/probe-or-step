"""Fit each representation once. Freeze it before calibrating the observation model."""
import json
from pathlib import Path
import sys
import numpy as np
import torch
from sklearn.cluster import KMeans
from pilot import RADIUS, ANGLE, wrap
from route import GOALS
from network import FIT, SEEDS, bank, train, predict_bank


def calibrate(net,x,y,paths,seed):
    codes = net.targets(y).numpy()
    estimates = predict_bank(net,x).numpy()
    cluster = KMeans(4,n_init=20,random_state=seed).fit(codes[:FIT].reshape(FIT,-1))
    state = cluster.predict(codes.reshape(len(x),-1))
    prototypes = cluster.cluster_centers_.reshape(4,4,-1)
    channel = np.full((4,4,4),.25)
    for g in range(4):
        pred = estimates[FIT:,g].reshape(len(x)-FIT,-1)
        obs = ((pred[:,None]-prototypes[None,:,g])**2).sum(-1).argmin(-1)
        np.add.at(channel[g],(state[FIT:],obs),1)
    channel /= channel.sum(-1,keepdims=True)
    rewards = []
    for goal in GOALS:
        distance = np.linalg.norm(paths[...,:2]-goal[:2],axis=-1).max(-1)
        angle = abs(wrap(paths[...,2]-goal[2])).max(-1)
        score = -distance/RADIUS-angle/ANGLE
        rewards.append([score[state==i].mean(0) for i in range(4)])
    return dict(prototypes=torch.tensor(prototypes),channel=torch.tensor(channel),
                rewards=torch.tensor(np.array(rewards)),counts=torch.tensor(np.bincount(state)))


if __name__ == '__main__':
    directory, out = map(Path,sys.argv[1:3])
    out.mkdir(exist_ok=True,parents=True)
    x,y,paths = bank(directory,20000,24)
    summary = {}
    modes = sys.argv[3:] or ['jepa','direct','fixed']
    for mode in modes:
        for seed in SEEDS:
            net,history = train(x[:FIT],y[:FIT],mode,seed)
            params = calibrate(net,x,y,paths,seed)
            key = mode+str(seed)
            torch.save(dict(mode=mode,seed=seed,network=net.state_dict(),**params),out/(key+'.pt'))
            summary[key] = dict(loss=history,counts=params['counts'].tolist(),
                                trainable=sum(p.numel() for p in net.parameters() if p.requires_grad))
            print(key,summary[key],flush=True)
    (out/('training.json' if len(modes)>1 else modes[0]+'-training.json')).write_text(json.dumps(summary,indent=2))
