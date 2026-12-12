"""Compare a learned latent innovation with feedback and no-feedback controls."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from consequence_train import Predictor,W
from feedback_data import load,rng


class Direct(nn.Module):
    def __init__(self,channels,size):
        super().__init__()
        self.gru = nn.GRU(channels+size,W,batch_first=True)
        self.head = nn.Linear(W,size**2)
        self.size = size

    def forward(self,x,w,a):
        # Encode the initial trace once, then append the executed command and response.
        h = self.gru(F.pad(x,(0,self.size)))[1]
        h = h.repeat_interleave(w.shape[1],dim=1)
        cmd = F.one_hot(a,self.size).float().unsqueeze(2).expand(-1,-1,w.shape[2],-1)
        obs = torch.cat([w,cmd],-1).flatten(0,1)
        z = self.gru(obs,h)[1][0]
        return self.head(z).reshape(len(x),w.shape[1],-1)


def rollout(model,h):
    # h has one column per executed first action in the batch.
    n,columns,_ = h.shape
    size = model.size
    for stage in (1,2):
        actions = model.actions[stage][:size]
        prev = h.repeat_interleave(size,dim=1)
        a = actions.repeat(n*h.shape[1],1)
        h = model.step(a,prev.flatten(0,1)).reshape(n,-1,W)
    return model.head(h).reshape(n,columns,size**2)


def learn(module,objective,n,seed):
    opt = torch.optim.AdamW(module.parameters(),lr=.003)
    gen = torch.Generator().manual_seed(seed)
    for _ in range(40):
        for ids in torch.randperm(n,generator=gen).split(16):
            opt.zero_grad()
            loss = objective(ids)
            loss.backward()
            opt.step()
    return module.eval()


def run(task,i,folder):
    x,w,y,v,obs,_ = load(task)
    size = y.shape[2]
    base = torch.load(folder/f'{task}{i}.pt',map_location='cpu',weights_only=True)
    model = Predictor(x.shape[-1],size,True)
    model.load_state_dict(base['model'])
    model.eval().requires_grad_(False)
    target = nn.GRU(x.shape[-1],W,batch_first=True)
    target.load_state_dict(base['target'])
    target.eval().requires_grad_(False)
    seed = int(rng(180+i).integers(2**31))
    torch.manual_seed(seed)
    mu,sd = x.mean((0,1,2)),x.std((0,1,2)).clip(1e-8)
    def norm(a):
        return torch.tensor((a-mu)/sd,dtype=torch.float32).flatten(0,1)
    def encode(a):
        return F.normalize(target(a.flatten(0,1))[1][0].reshape(len(a),-1,W),dim=-1)
    def select(a):
        return a[torch.arange(len(a)),first].unsqueeze(1)
    # First action and the no-update plan depend only on the initial observation.
    X,V,A = norm(x),norm(v),norm(w)
    Y = torch.tensor(y,dtype=torch.float32).flatten(0,1)
    first = base['first'].flatten()
    plan,hv = [],[]
    for batch in V.split(64):
        logits,states,_ = model(batch)
        plan.append(logits[-1].sigmoid().argmax(-1))
        hv.append(states[0])
    plan = torch.cat(plan)
    assert torch.equal(plan//(size**2),first)
    H = model(X)[1][0]
    h = select(torch.cat(hv))
    # Gather only the measured window for this action. The deliberately
    # mismatched control uses the same action on the next paired condition.
    measured = select(norm(obs))
    half = obs.shape[1]//2
    idx = np.arange(2*half).reshape(2,half)
    other = np.roll(idx,-1,axis=1).ravel()
    mismatch = select(norm(obs[:,other]))
    Z,z,bad = encode(A),encode(measured),encode(mismatch)
    U,u = F.normalize(H,dim=-1),F.normalize(h,dim=-1)
    def suffix(t):
        return t.sigmoid().argmax(-1).flatten()
    choices = dict(keep=plan%(size**2))
    assert torch.equal(suffix(rollout(model,h)),choices['keep'])
    for name,features,query in [('error',Z-U,z-u),('obs',Z,z),('state',U,u)]:
        layer = nn.Linear(W,W,bias=False)
        nn.init.zeros_(layer.weight)
        def objective(ids):
            pred = rollout(model,H[ids]+layer(features[ids]))
            return F.binary_cross_entropy_with_logits(pred,Y[ids])
        learn(layer,objective,len(X),seed)
        with torch.no_grad():
            choices[name] = suffix(rollout(model,h+layer(query)))
            if name=='error':
                choices['mismatch'] = suffix(rollout(model,h+layer(bad-u)))
                choices['zero'] = suffix(rollout(model,h+layer(torch.zeros_like(u))))
                assert torch.equal(choices['zero'],choices['keep'])
    torch.manual_seed(seed)
    direct = Direct(x.shape[-1],size)
    commands = torch.arange(size).expand(len(X),-1)
    def objective(ids):
        return F.binary_cross_entropy_with_logits(direct(X[ids],A[ids],commands[ids]),Y[ids])
    learn(direct,objective,len(X),seed)
    with torch.no_grad():
        choices['gru'] = suffix(direct(V,measured,first[:,None]))
    result = {k:a.numpy().reshape(*v.shape[:2]).astype('u1') for k,a in choices.items()}
    result.update(first=base['first'].numpy().astype('u1'),seed=seed,
                  surprise=(1-(z*u).sum(-1)).numpy().reshape(*v.shape[:2]))
    np.savez_compressed(folder/f'{task}{i}.npz',**result)
    print(task,i,'feedback replay complete',flush=True)


if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),Path(sys.argv[3]))
