"""Supervised consequence prediction with paired direct and embedding controls."""
from copy import deepcopy
from itertools import product
import sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import consequence_data as data

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
W = 32
NAMES = ['direct','direct_aux','recurrent','jepa']


class Predictor(nn.Module):
    def __init__(self,channels,size,recurrent):
        super().__init__()
        self.size = size
        self.recurrent = recurrent
        self.encoder = nn.GRU(channels,W,batch_first=True)
        self.head = nn.Linear(W,1)
        if recurrent:
            self.step = nn.GRUCell(size+3,W)
        else:
            self.step = nn.Sequential(nn.Linear(W+3*size,2*W),nn.Tanh(),
                                      nn.Linear(2*W,W),nn.Tanh())
        self.actions = []
        for k in (1,2,3):
            seq = torch.tensor(list(product(range(size),repeat=k)))
            onehot = F.one_hot(seq,size).float()
            if recurrent:
                time = torch.eye(3)[k-1].expand(len(seq),-1)
                self.actions.append(torch.cat([onehot[:,-1],time],-1))
            else:
                self.actions.append(F.pad(onehot,(0,0,0,3-k)).flatten(1))

    def forward(self,x):
        start = self.encoder(x)[1][0]
        h = start[:,None]
        states,logits = [],[]
        for actions in self.actions:
            a = actions[None].expand(len(x),-1,-1)
            if self.recurrent:
                prev = h.repeat_interleave(self.size,dim=1)
                h = self.step(a.flatten(0,1),prev.flatten(0,1)).view(len(x),-1,W)
            else:
                h = self.step(torch.cat([start[:,None].expand(-1,len(actions),-1),a],-1))
            states.append(h)
            logits.append(self.head(h).squeeze(-1))
        return logits,states,start


def train(bank,name,seed,*,return_model=False):
    x,y,future,v,_ = bank
    size = y[0].shape[-1]
    mu,sd = x.mean((0,1,2)),x.std((0,1,2)).clip(1e-8)
    def tensor(a):
        return torch.as_tensor(np.array(a,dtype='f4')).flatten(0,1)
    inputs,query = [tensor((a-mu)/sd) for a in (x,v)]
    truth = [tensor(a) for a in y]
    windows = [tensor((a-mu)/sd) for a in future]
    torch.manual_seed(seed)
    perm = torch.Generator().manual_seed(seed)
    model = Predictor(x.shape[-1],size,name in ('recurrent','jepa'))
    aux = name in ('direct_aux','jepa')
    target = deepcopy(model.encoder).requires_grad_(False)
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    for epoch in range(40):
        for ids in torch.randperm(len(inputs),generator=perm).split(16):
            logits,states,_ = model(inputs[ids])
            loss = sum(F.binary_cross_entropy_with_logits(a,b[ids]) for a,b in zip(logits,truth))/3
            if aux:
                with torch.no_grad():
                    seq = torch.cat([w[ids] for w in windows],1)
                    code = target(seq.flatten(0,1))[1][0].view(len(ids),-1,W)
                    targets = code.split([size,size**2,size**3],dim=1)
                align = sum(1-F.cosine_similarity(a,b,dim=-1).mean() for a,b in zip(states,targets))/3
                loss = loss+.25*align
            opt.zero_grad()
            loss.backward()
            opt.step()
            if aux:
                with torch.no_grad():
                    for old,new in zip(target.parameters(),model.encoder.parameters()):
                        old.lerp_(new,.01)
    with torch.no_grad():
        codes,prob = [],[[],[],[]]
        for batch in query.split(64):
            logits,_,z = model(batch)
            codes.append(z)
            for dst,a in zip(prob,logits):
                dst.append(a.sigmoid())
        pred = [torch.cat(a).numpy().reshape(*v.shape[:2],-1) for a in prob]
        z = torch.cat(codes).numpy().astype(float)
        eig = np.linalg.svd(z-z.mean(0),compute_uv=False)**2
        eig /= max(eig.sum(),1e-20)
        rank = np.exp(-(eig*np.log(eig.clip(1e-20))).sum())
        # Relabel every command by a cyclic shift, holding the observation fixed.
        rolled = np.roll(np.arange(size**3).reshape((size,)*3),1,axis=(0,1,2)).ravel()
        change = np.abs(pred[-1]-pred[-1][...,rolled]).mean()
        diagnostic = np.array([sum(p.numel() for p in model.parameters()),z.std(0).mean(),rank,change])
    if return_model:
        return pred,diagnostic,model,target
    return pred,diagnostic


if __name__=='__main__':
    task,i,path = sys.argv[1:]
    bank = getattr(data,task)()
    seed = int(data.rng(162+int(i)).integers(2**31))
    records = {}
    for name in NAMES:
        pred,diagnostic = train(bank,name,seed)
        records[name] = data.metrics(pred,bank[-1])
        records[name+'_diag'] = diagnostic
        print(task,i,name,'complete',flush=True)
    np.savez_compressed(path,seed=seed,**records)
