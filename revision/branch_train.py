"""Learn three counterfactual values without access to the realized probe packet."""
from copy import deepcopy
from pathlib import Path
import sys
import numpy as np
from scipy.special import softmax
from sklearn.covariance import LedoitWolf
import torch
from torch import nn
from torch.nn import functional as F
from branch_data import build,ridge,rng,PRICE

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
W = 32
NAMES = ['direct','direct_aux','rollout','jepa']


class Choices(nn.Module):
    def __init__(self,width,size,recurrent):
        super().__init__()
        self.size = size
        self.recurrent = recurrent
        self.encoder = nn.GRU(width,W,batch_first=True)
        self.initial = nn.Linear(W+size,W)
        self.value = nn.Linear(W,1)
        if recurrent:
            self.advance = nn.GRUCell(size+1,W)
        else:
            self.advance = nn.Sequential(nn.Linear(W+2*size+1,2*W),nn.Tanh(),
                                         nn.Linear(2*W,W),nn.Tanh())

    def forward(self,history,first,plans):
        h = self.encoder(history)[1][0]
        u = F.one_hot(first,self.size).float()
        h = self.initial(torch.cat([h,u],-1)).tanh()
        h = h[:,None].expand(-1,3,-1).reshape(-1,W)
        cmd = torch.stack([plans//self.size,plans%self.size],-1).reshape(-1,2)
        probe = (torch.arange(3)==2).repeat(len(history))[:,None].float()
        if self.recurrent:
            extra = torch.zeros(len(h),self.size+1)
            extra[:,-1] = 1
            h = torch.where(probe.bool(),self.advance(extra,h),h)
            for k in (0,1):
                h = self.advance(F.one_hot(cmd[:,k],self.size+1).float(),h)
        else:
            actions = F.one_hot(cmd,self.size).float().flatten(1)
            h = self.advance(torch.cat([h,actions,probe],1))
        return self.value(h).sigmoid().reshape(-1,3),h.reshape(-1,3,W)


def model_fit(train,val,size,seed,name):
    # Batch over observed histories. All three labels of one history stay together.
    train_x = train['history']
    mu,sd = train_x.mean((0,1,2)),train_x.std((0,1,2)).clip(1e-8)
    def norm(a):
        return torch.tensor((a-mu)/sd,dtype=torch.float32).flatten(0,1)
    def pack(d):
        return (norm(d['history']),torch.as_tensor(d['action']).flatten(),
                torch.as_tensor(d['plans']).flatten(0,1))
    inputs,query = pack(train),pack(val)
    labels = torch.tensor(train['labels'][...,:3],dtype=torch.float32).flatten(0,1)
    future = [norm(t) for t in train['future']]
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = Choices(train_x.shape[-1],size,name in ('rollout','jepa'))
    target = deepcopy(model.encoder).requires_grad_(False)
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    aux = name in ('direct_aux','jepa')
    for epoch in range(40):
        for ids in torch.randperm(len(labels),generator=gen).split(16):
            pred,z = model(*(a[ids] for a in inputs))
            residual = pred-labels[ids]
            loss = residual.square().mean()+(residual-residual.roll(1,1)).square().mean()
            if aux:
                with torch.no_grad():
                    code = torch.stack([target(t[ids])[1][0] for t in future],1)
                loss = loss+.25*(1-F.cosine_similarity(z,code,dim=-1)).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            if aux:
                with torch.no_grad():
                    for old,new in zip(target.parameters(),model.encoder.parameters()):
                        old.lerp_(new,.01)
    with torch.no_grad():
        pred,z = model(*query)
        # When keeping and correcting prescribe the same action, use keep on ties.
        same = query[2][:,0]==query[2][:,1]
        assert torch.allclose(pred[same,0],pred[same,1],atol=1e-6)
        pred[same,1] = pred[same,0]
        z = z.flatten(0,1).double()
        eig = torch.linalg.svdvals(z-z.mean(0)).square()
        eig /= eig.sum().clamp_min(1e-12)
        rank = (-(eig*eig.clamp_min(1e-12).log()).sum()).exp()
        diag = np.array([sum(v.numel() for v in model.parameters()),rank.item(),z.std(0).mean().item()])
        return pred.numpy().reshape(*val['action'].shape,3),diag


def references(train,val,size):
    y = train['labels'][...,:3].astype(float)
    n,m,_ = y.shape
    def features(d):
        actions = np.eye(size)[d['action']]
        suffix = d['plans']
        plans = np.concatenate([np.eye(size)[suffix//size],np.eye(size)[suffix%size]],-1)
        histories = d['history'].reshape(*actions.shape[:2],-1)
        return np.concatenate([histories,actions,plans.reshape(*actions.shape[:2],-1)],-1)
    x,v = features(train),features(val)
    r = ridge(x.reshape(n*m,-1),v.reshape(-1,v.shape[-1]),y.reshape(n*m,-1))
    # Approximate Bayesian branch-value reader. Infer training mode using
    # continuous predecision evidence. Marginalize empirical action-specific rates.
    s = train['history'].reshape(n,m,-1).astype(float)
    w = val['history'].reshape(*v.shape[:2],-1).astype(float)
    mu,sd = s.mean((0,1)),s.std((0,1)).clip(1e-8)
    s,w = (s-mu)/sd,(w-mu)/sd
    centers = s.mean(0)
    inv = LedoitWolf().fit((s-centers).reshape(n*m,-1)).precision_
    err = w[:,:,None]-centers
    lp = -.5*((err@inv)*err).sum(-1)
    b = np.empty((*w.shape[:2],3))
    for a in range(size):
        mask = (train['action']==a)
        count = mask.sum(0)
        rates = np.divide((y*mask[...,None]).sum(0),count[:,None],
                          out=y.mean(0),where=count[:,None]>0)
        used = val['action']==a
        posterior = softmax(lp[used]+np.log((count+1)/(n+size)),axis=1)
        b[used] = posterior@rates
    return dict(constant=np.broadcast_to(y.mean((0,1)),b.shape),ridge=r.reshape(b.shape),bayes=b)


def run(task,i,folder,dest):
    train,val = next(build(task,folder,only=i))
    size = 4 if task=='walk' else 7
    seed = int(rng(192+i).integers(2**31))
    records = {k:val[k] for k in ('action','plans','realized','feasible','labels')}
    records.update(seed=seed,fit_rates=train['labels'].mean((0,1)),**references(train,val,size))
    for name in NAMES:
        records[name],records[name+'_diag'] = model_fit(train,val,size,seed,name)
        print(task,i,name,flush=True)
    np.savez_compressed(Path(dest)/f'{task}{i}.npz',**records)


if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4])
