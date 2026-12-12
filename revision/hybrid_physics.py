"""Stationary pulse responses, differentiable nominal law and matched corrections."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize_scalar
import torch
from torch import nn
from torch.nn import functional as F
from pilot import p,rng

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
LOW,HIGH = p.MODES.min(0),p.MODES.max(0)
SCALE = np.array([.15,5.,2.])
SIZES = (21,41)
COHORTS = dict(interior=.8,exterior=.8,strong=1.6,zero=0.)
MODELS = ['nominal','scalar','residual','jepa','exact']


def grid(size):
    axis = LOW+((np.arange(size)[:,None]+.5)/size)*(HIGH-LOW)
    return np.array(list(product(*axis.T)))


def physics(modes,beta):
    if beta==0:
        return p.generate_bank(modes)[...,:3]
    assert beta>0
    mass,mu = modes.T
    force,t = p.COMMANDS.T
    drag = 9.81*mu[:,None]
    drive = np.maximum(0,abs(force)/mass[:,None]-drag)
    x = beta*t
    speed = drive*(-np.expm1(-x))/beta
    active = drive*(x+np.expm1(-x))/beta**2
    coast_time = np.log1p(beta*speed/drag)/beta
    coast = (speed-drag*coast_time)/beta
    assert np.all(t+coast_time<=2.)
    brake = np.divide(speed,coast_time,out=np.zeros_like(speed),where=coast_time>0)
    return np.sign(force)[None,:,None]*np.stack([active+coast,speed/t,-brake],-1)


def nominal(modes):
    mass,mu = modes.unbind(1)
    f,t = torch.as_tensor(p.COMMANDS,dtype=modes.dtype).T
    b = 9.81*mu[:,None]
    a = (f.abs()/mass[:,None]-b).relu()
    b = b.expand_as(a)
    d = .5*a*t.square()*(1+a/b)
    return f.sign()[None,:,None]*torch.stack([d,a,-b*(a>0)],-1)


class Hybrid(nn.Module):
    def __init__(self):
        super().__init__()
        self.encode = nn.Sequential(nn.Linear(3,32),nn.SiLU(),nn.Linear(32,32))
        self.step = nn.Sequential(nn.Linear(36,32),nn.SiLU(),nn.Linear(32,32))
        self.read = nn.Linear(32,3)
        nn.init.zeros_(self.read.weight)
        nn.init.zeros_(self.read.bias)
        self.register_buffer('scale',torch.tensor(SCALE,dtype=torch.float32))

    def forward(self,modes):
        u,t = torch.as_tensor(p.COMMANDS,dtype=modes.dtype).T
        base = nominal(modes)
        # Hypothesis and command only. Magnitudes enforce odd force symmetry.
        context = torch.cat([modes[:,None].expand(-1,len(u),-1),
                             torch.stack([u.abs()/7.5,t*4],1)[None].expand(len(modes),-1,-1)],2)
        h = self.step(torch.cat([self.encode(base.abs()/self.scale),context],-1))
        factors = self.read(h).tanh().exp()
        a = base[...,1].abs()*factors[...,0]
        b = 9.81*modes[:,1,None]*factors[...,1]
        d = .5*a*t.square()*(1+a/b)*factors[...,2]
        return u.sign()[None,:,None]*torch.stack([d,a,-b*(a>0)],-1),h


def fitted(i,aux):
    seed = int(rng(204+i).integers(2**31))
    torch.manual_seed(seed)
    train = grid(6)
    x = torch.tensor(train,dtype=torch.float32)
    y = torch.tensor(physics(train,.8),dtype=torch.float32)
    sigma = torch.tensor(p.SIGMA,dtype=torch.float32)
    model = Hybrid()
    teacher = deepcopy(model.encode).requires_grad_(False)
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    for _ in range(300):
        pred,h = model(x)
        loss = ((pred-y)/sigma).square().mean()
        if aux:
            code = teacher(y.abs()/model.scale)
            loss = loss+.25*(1-F.cosine_similarity(h,code,dim=-1)).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if aux:
            with torch.no_grad():
                for a,b in zip(teacher.parameters(),model.encode.parameters()):
                    a.lerp_(b,.01)
    return model.eval(),seed


@torch.no_grad()
def response(model,pairs):
    y,z = model(torch.tensor(pairs,dtype=torch.float32))
    z = z.reshape(-1,32).double()
    ev = torch.linalg.svdvals(z-z.mean(0)).square()
    ev /= ev.sum()
    rank = torch.exp(-(ev*ev.clamp_min(1e-15).log()).sum())
    return y.numpy().astype(float),float(rank)


def settings():
    inside = rng(200).uniform(LOW,HIGH,(32,2))
    stream = rng(201)
    spread = .5*(HIGH-LOW)
    outside = []
    while len(outside)<32:
        pair = stream.uniform(LOW-spread,HIGH+spread)
        if ((pair<LOW)|(pair>HIGH)).any():
            outside.append(pair)
    return inside,np.array(outside)


def prepare(folder):
    pairs = grid(6)
    target = physics(pairs,.8)
    def loss(b):
        return np.mean(((physics(pairs,b)-target)/p.SIGMA)**2)
    beta = minimize_scalar(loss,method='bounded',bounds=(0.,3.)).x
    inside,outside = settings()
    data = dict(beta=beta,inside=inside,outside=outside,
                noise=rng(202).normal(size=(32,16,3,3))*p.SIGMA,
                repeat=rng(203).normal(size=(512,3,3))*p.SIGMA)
    for n in SIZES:
        data[f'nominal{n}'] = physics(grid(n),0)
        data[f'scalar{n}'] = physics(grid(n),beta)
    for name in ('residual','jepa'):
        for i in range(5):
            model,seed = fitted(i,name=='jepa')
            data[f'seed{i}'] = seed
            for n in SIZES:
                data[f'{name}{i}_{n}'] = response(model,grid(n))[0]
            for tag,group in [('train',pairs),('inside',inside),('outside',outside)]:
                pred,rank = response(model,group)
                data[f'{name}{i}_{tag}'] = pred
                data[f'{name}{i}_{tag}_rank'] = rank
    np.savez_compressed(folder/'models.npz',**data)
    print('prepared matched fits',beta,flush=True)


if __name__=='__main__':
    prepare(Path(sys.argv[1]))
