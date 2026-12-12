"""Balanced one-step outcome regressors. All 64 fits use the same frozen targets."""
import gzip
import json
from itertools import product
import numpy as np
from scipy.special import expit
from pilot import p,w,rng


def data(task, fresh=False):
    if task=='push':
        bank = p.generate_bank(p.MODES[:2])
        noise = rng(80 if fresh else 60).normal(size=(512 if fresh else 640,2,3))
        x = bank[None,:,1,:3]+noise*p.SIGMA
        end = bank[:,1,0,None]+bank[:,:7,0]
        pose = np.broadcast_to(end[None,:,:,None],(len(x),2,7,1))
        return x,abs(pose[...,0]-.13)<=p.RADIUS,pose
    grid = {}
    files = ['menu'] if fresh else ['approach','match','matched_validation','packet']
    for stem in files:
        with gzip.open('revision/'+stem+'.jsonl.gz','rt') as f:
            for r in map(json.loads,f):
                if r['branch']=='0.2':
                    key = (r['seed'],r['support'],r['action'])
                    assert key not in grid
                    grid[key] = r
    ids = list(range(2026121700,2026121828)) if fresh else [
        *range(2026121300,2026121364),*range(2026121400,2026121464),
        *range(2026121500,2026121628)]
    keys = list(product(ids,w.SUPPORTS,range(16)))
    assert set(keys)==set(grid)
    def field(name):
        a = np.array([grid[k][name] for k in keys])
        assert np.isfinite(a).all()
        return a.reshape(len(ids),2,16,*a.shape[1:])
    feat = field('feature')
    assert np.all(feat==feat[:,:,:1])
    dwell = field('dwell')
    y = w.outcome((None,dwell,field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    return np.log(feat[:,:,0].clip(1e-8)),y,dwell.mean(-2)


def train(task,j):
    _,y,pose = data(task)
    n = y.shape[-1]
    d = pose.shape[-1]
    mu = pose[:64].mean((0,1,2))
    sd = pose[:64].std((0,1,2))
    transform = np.linalg.qr(rng(81+j).normal(size=(16,d)))[0].T
    target = ((pose-mu)/sd)@transform
    design = np.c_[np.ones(2*n),np.repeat([-1.,1.],n),np.tile(np.eye(n),(2,1))]
    desired = np.concatenate([target[:64].mean(0),y[:64].mean(0)[...,None]],-1).reshape(2*n,17)
    decoder = np.linalg.lstsq(target[:64].reshape(-1,16),((pose[:64]-mu).reshape(-1,d)),rcond=1e-10)[0]
    assert np.allclose(target@decoder+mu,pose)
    gen = rng(83+j)
    params = []
    for a,b in [(n+2,64),(64,16),(16,17)]:
        params.extend([gen.normal(size=(64,a,b))*np.sqrt(2/(a+b)),np.zeros((64,1,b))])
    first = [np.zeros_like(z) for z in params]
    second = [np.zeros_like(z) for z in params]
    def forward():
        a,b,c,e,f,g = params
        h = np.tanh(design@a+b)
        z = np.tanh(h@c+e)
        out = z@f+g
        out[:,:,-1] = expit(out[:,:,-1])
        return h,z,out
    for step in range(1,2001):
        h,z,out = forward()
        grad = (out-desired)/(2*n)
        grad[:,:,:16] *= 2/16
        gz = (grad@params[4].transpose(0,2,1))*(1-z*z)
        gh = (gz@params[2].transpose(0,2,1))*(1-h*h)
        grads = [design.T@gh,gh.sum(1,keepdims=True),h.transpose(0,2,1)@gz,
                 gz.sum(1,keepdims=True),z.transpose(0,2,1)@grad,grad.sum(1,keepdims=True)]
        for par,m,v,delta in zip(params,first,second,grads):
            m *= .9
            m += .1*delta
            v *= .999
            v += .001*delta**2
            par -= .0003*(m/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1e-8)
    pred = forward()[-1].reshape(64,2,n,17)
    assert np.isfinite(pred).all()
    sel = slice(128,256)
    code = pred[:,:,:,:16]
    latent = ((code[:,None]-target[None,sel])**2).mean((1,2,3,4))
    physical = code@decoder+mu
    rmse = np.sqrt(((physical[:,None,...,:2]-pose[None,sel,...,:2])**2).sum(-1).mean((1,2,3)))
    np.savez('revision/menu_'+task+'.npz',probs=pred[...,16],tracking=rmse,latent=latent,
             physical=physical,teacher=transform,**{'param'+str(i):p for i,p in enumerate(params)})


if __name__=='__main__':
    for j,task in enumerate(('walk','push')):
        train(task,j)
