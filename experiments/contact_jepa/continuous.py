"""JEPA-only controller with continuous latent queries and no four-class adapter."""
from pathlib import Path
import sys
import json
import numpy as np
from scipy.special import softmax
from scipy.spatial.distance import cdist
from sklearn.linear_model import Ridge
import torch

from network import ContactPredictor, SEEDS, FIT, bank, predict_bank
from route import (ACTIONS, ANGLE, Bench, COST, FIRST, GOALS, RADIUS,
                   compose, current, relative, schedule, wrap)

KEEP = .85
ARMS = ('full','blind','one')


def export_memory(fit,weights,out):
    x,y,_ = bank(fit,20000,24)
    x,y = x[FIT:],y[FIT:]
    for seed in SEEDS:
        net = ContactPredictor('jepa')
        net.load_state_dict(torch.load(weights/f'jepa{seed}.pt',map_location='cpu',
                                       weights_only=True)['network'])
        net.eval()
        z = predict_bank(net,x).numpy().astype(float)
        # Match the diagnostic ridge probe on the terminal window.
        target = ((y-net.ym)/net.ys).numpy()[...,-1,:]
        features = z[..., -1,:].reshape(-1,net.width)
        decoder = Ridge(alpha=1.).fit(features,target.reshape(-1,4))
        residual = decoder.predict(features).reshape(target.shape)
        poses = net.ym.numpy()[...,-1,:]+net.ys.numpy()[...,-1,:]*residual
        np.savez_compressed(out/f'memory{seed}.npz',keys=z.reshape(len(x),4,-1),
                            poses=poses,coef=decoder.coef_,intercept=decoder.intercept_)


class Continuous:
    def __init__(self,weights,seed,multiplier=1.):
        # Only the online network and the new calibrated memory are consulted.
        self.net = ContactPredictor('jepa')
        self.net.load_state_dict(torch.load(weights/f'jepa{seed}.pt',weights_only=True,
                                             map_location='cpu')['network'])
        self.net.eval()
        with np.load(weights/f'memory{seed}.npz') as data:
            self.keys = data['keys'].transpose(1,0,2).copy()
            poses = data['poses']
        self.n = len(poses)
        self.uniform = np.full(self.n,1/self.n)
        self.squared = np.stack([cdist(k,k,'sqeuclidean') for k in self.keys])
        self.width = multiplier*np.median(np.sqrt(np.partition(self.squared,8,axis=-1)[:,:,8]),axis=1)
        if np.any(self.width<=0):
            raise ValueError('Degenerate memory')
        self.kernel = np.exp(-self.squared/(2*self.width[:,None,None]**2))
        self.mass = self.kernel.sum(2)
        self.likelihood = self.kernel/self.mass[:,:,None]
        # Score decoded mean poses. Simulation scores the maximum error over the dwell.
        self.rewards = np.stack([-np.linalg.norm(poses[...,:2]-goal[:2],axis=-1)/RADIUS
                                 -abs(wrap(poses[...,2]-goal[2]))/ANGLE for goal in GOALS])
        self.future = (self.rewards-COST[None,None,:,None]).reshape(16,self.n,40)

    def plan(self,t,prior):
        # Joint weights for each (gesture, imagined signal, anchor).
        joint = self.likelihood.transpose(0,2,1)*prior
        mass = joint.sum(-1,keepdims=True)
        posterior = (joint/mass).reshape(-1,self.n)
        mass = mass[:,:,0]
        now = np.stack([(joint[g]@self.rewards[t,:,g]).max(1).sum() for g in range(4)])-COST
        blind_now = np.array([(prior@self.rewards[t,:,g]).max() for g in range(4)])-COST
        total = now.copy()
        no_signal = blind_now.copy()
        # The next observation is the only one imagined. Later observations are
        # acquired on execution and the planner is restarted at each block.
        for k in range(1,min(6,len(GOALS)-t)):
            values = self.future[t+k]
            projected = KEEP**k * posterior + (1-KEEP**k)*self.uniform
            total += ((projected@values).max(-1).reshape(4,-1)*mass).sum(-1)
            no_signal += ((KEEP**k*prior+(1-KEEP**k)*self.uniform)@values).max()
        blind = total.copy()
        blind[1::2] = no_signal[1::2]
        return dict(full=total,blind=blind,one=now)

    @torch.no_grad()
    def observe(self,g,packet,prior):
        pred = self.net(torch.as_tensor(packet[None],dtype=torch.float32),torch.tensor([g]))
        query = pred.numpy().reshape(1,-1)
        distance = cdist(query,self.keys[g],'sqeuclidean')[0]
        logits = -distance/(2*self.width[g]**2)-np.log(self.mass[g])
        return softmax(np.log(prior)+logits),float(np.sqrt(distance.min())/self.width[g])


def run(bench,model,seed,arm,friction,erase=None,adapted=None,schedule_seed=None):
    bench.p.body_cmd[:] = 0
    bench.m.geom_friction[bench.floor] = friction
    bench.reset(seed)
    belief = model.uniform.copy()
    rows, upright = [], True
    for t,(tau,scale) in enumerate(schedule(seed-2000 if schedule_seed is None else schedule_seed)):
        bench.m.geom_solref[bench.floor] = [tau/1000,1.]
        bench.m.geom_friction[bench.floor,0] = friction[0]*scale
        origin = current(bench)
        goal = compose(origin,GOALS[t])
        prior = KEEP*belief+(1-KEEP)*model.uniform
        scores = model.plan(t,prior)
        g = int(scores[arm].argmax())
        ticks = (15,25)[g//2]
        cmd,roll = FIRST[g%2]
        signals = []

        def record(_):
            signals.append([*bench.p.get_base_ang_vel(), *bench.p.get_joint_pos_relative(),
                            *bench.p.get_joint_vel()])

        bench.record_tick = record
        bench.p.body_cmd[3] = roll
        initial,_ = bench.run(cmd,ticks)
        bench.p.body_cmd[:] = 0
        bench.record_tick = None
        pose = np.r_[relative(origin,initial[-1,:3]),initial[-1,3]]
        trace = np.log(np.maximum(1e-8,np.sqrt(np.mean(np.square(signals[-20:]),axis=0))))
        reader = adapted if t and adapted is not None else model
        belief,dist = reader.observe(g,np.r_[pose,trace],prior)
        if erase==t:
            belief = prior.copy()
        follow = int((belief@model.rewards[t,:,g]).argmax())
        length = (50,60)[follow//5]
        move,_ = bench.run(ACTIONS[follow%5],length)
        hold,_ = bench.run((0,0,0),110-ticks-length)
        upright &= min(initial[:,3].min(),move[:,3].min(),hold[:,3].min())>=.5
        d = np.linalg.norm(hold[-10:,:2]-goal[:2],axis=-1).max()
        a = abs(wrap(hold[-10:,2]-goal[2])).max()
        u = -d/RADIUS-a/ANGLE-COST[g]-5*(not upright)
        rows.append(dict(gesture=g,follow=follow,prior=prior.tolist(),belief=belief.tolist(),
                         scores={k:v.tolist() for k,v in scores.items()},nearest=dist,
                         distance=float(d),yaw=float(a),utility=float(u),
                         upright=bool(upright),hit=int(upright and d<=RADIUS and a<=ANGLE)))
    bench.m.geom_friction[bench.floor] = friction
    return rows


if __name__ == '__main__':
    if sys.argv[1]=='export':
        export_memory(*map(Path,sys.argv[2:]))
    else:
        _,weights,rl,walk,out,shard,count = sys.argv
        bench = Bench(Path(rl).resolve(),Path(walk))
        friction = bench.m.geom_friction[bench.floor].copy()
        for fit in SEEDS:
            model = Continuous(Path(weights),fit)
            for seed in range(33000+int(shard),33024,int(count)):
                for arm in ARMS:
                    path = Path(out)/f'{fit}-{seed}-{arm}.json'
                    rows = run(bench,model,seed,arm,friction)
                    path.write_text(json.dumps(rows,allow_nan=False))
