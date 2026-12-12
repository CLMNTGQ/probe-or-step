"""Small action-conditioned joint-embedding predictor for contact observations."""
from copy import deepcopy
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from pilot import load

torch.set_num_threads(1)
WINDOWS = (55, 80, 110)
SEEDS = (11, 29, 47)
FIT = 48  # 12 resets x four simulator forks, all gestures stay in one split
EMA = .99


def bank(directory, start, count):
    paths, features = load(directory, start, count)
    paths = paths.reshape(-1,4,10,110,4)
    packets = np.concatenate([f[1] for f in features], axis=2).reshape(-1,4,35)
    # Each window is disjoint from the packet and every other target window.
    future = np.stack([paths[...,t-10:t,:].mean(-2) for t in WINDOWS],axis=-2)
    return (torch.as_tensor(packets,dtype=torch.float32),
            torch.as_tensor(future,dtype=torch.float32),paths[..., -10:, :3].astype(float))


def mlp(d, h, out):
    return nn.Sequential(nn.Linear(d,h),nn.SiLU(),nn.Linear(h,out))


class ContactPredictor(nn.Module):
    """The target branch is a lagged copy of the shared kinematic encoder."""
    def __init__(self, mode):
        super().__init__()
        if mode not in ('direct','jepa','fixed'):
            raise ValueError(mode)
        self.mode = mode
        self.width = 4 if mode=='direct' else 16
        self.pose = nn.Sequential(mlp(4,48,16),nn.LayerNorm(16))
        self.teacher = deepcopy(self.pose).requires_grad_(False)
        self.sensor = mlp(31,48,16)
        self.context = mlp(36,64,32)
        self.predictor = mlp(32+10,96,3*self.width)
        # Training only. Apply the same online encoder to intermediate poses.
        self.next_window = mlp(16+4+10+2,48,self.width)
        self.register_buffer('xm',torch.zeros(4,35))
        self.register_buffer('xs',torch.ones(4,35))
        self.register_buffer('ym',torch.zeros(4,10,3,4))
        self.register_buffer('ys',torch.ones(4,10,3,4))

    @torch.no_grad()
    def normalize_from_fit(self,x,y):
        self.xm.copy_(x.mean(0))
        self.xs.copy_(x.std(0).clamp_min(1e-5))
        self.ym.copy_(y.mean(0))
        self.ys.copy_(y.std(0).clamp_min(1e-5))

    @torch.no_grad()
    def update_teacher(self):
        for slow, online in zip(self.teacher.parameters(),self.pose.parameters()):
            slow.lerp_(online,1-EMA)

    @torch.no_grad()
    def targets(self, y):
        residuals = (y-self.ym)/self.ys
        return residuals if self.mode=='direct' else self.teacher(residuals)

    def forward(self, packet, gesture):
        """One observed packet per sample, ten parallel imagined continuations."""
        x = (packet-self.xm[gesture])/self.xs[gesture]
        g = F.one_hot(gesture,4).float()
        h = self.context(torch.cat([self.pose(x[:,:4]),self.sensor(x[:,4:]),g],-1))
        actions = torch.eye(10,device=h.device).expand(len(h),-1,-1)
        prediction = self.predictor(torch.cat([h[:,None].expand(-1,10,-1),actions],-1))
        return prediction.reshape(len(h),10,3,self.width)

    def loss(self, x, y, target, row, gesture):
        # The forward pass cannot access the future, its labels or other forks.
        prediction = self(x[row,gesture],gesture)
        t = target[row,gesture]
        main = F.mse_loss(prediction,t)
        z = self.pose(((y[row,gesture]-self.ym[gesture])/self.ys[gesture])[:,:,:2])
        g = F.one_hot(gesture,4).float()[:,None,None].expand(-1,10,2,-1)
        a = torch.eye(10)[None,:,None].expand(len(row),-1,2,-1)
        k = torch.eye(2)[None,None].expand(len(row),10,-1,-1)
        aux = F.mse_loss(self.next_window(torch.cat([z,g,a,k],-1)),t[:,:,1:])
        flat = z.flatten(0,2)
        variance = F.relu(.7-torch.sqrt(flat.var(0)+1e-4)).mean()
        centered = flat-flat.mean(0)
        cov = centered.T @ centered/(len(flat)-1)
        redundancy = (cov-torch.diag(cov.diag())).square().sum()/16
        return main + .3*aux + .5*variance + .015*redundancy


def train(x,y,mode,seed):
    assert len(x)==len(y)==FIT
    torch.manual_seed(seed)
    net = ContactPredictor(mode)
    net.normalize_from_fit(x,y)
    opt = torch.optim.AdamW((p for p in net.parameters() if p.requires_grad),lr=.002)
    sampler = torch.Generator().manual_seed(seed+1)
    history = []
    for epoch in range(120):
        total = 0.
        for ids in torch.randperm(len(x)*4,generator=sampler).split(64):
            opt.zero_grad(set_to_none=True)
            loss = net.loss(x,y,net.targets(y),ids//4,ids%4)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),5.)
            opt.step()
            if mode != 'fixed':
                net.update_teacher()
            total += loss.item()/3
        if epoch in (0,9,29,59,89,119):
            history.append([epoch+1,total])
    return net.eval(),history


@torch.no_grad()
def predict_bank(net,x):
    g = torch.arange(4).repeat(len(x))
    return net(x.reshape(-1,35),g).reshape(len(x),4,10,3,net.width)
