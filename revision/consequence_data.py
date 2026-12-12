"""Development observations and all prefix labels. No validation sensor targets."""
from itertools import product
import numpy as np
from scipy.special import softmax
from sklearn.covariance import LedoitWolf
from sklearn.linear_model import Ridge
from pilot import p,rng


def labels(y,size):
    assert y.shape[-1]==size**3
    return [y.reshape(*y.shape[:-1],size**k,-1).any(-1) for k in (1,2,3)]


def walk():
    with np.load('revision/consequences.npz') as z:
        assert np.array_equal(z['fit_ids'],np.arange(2026121900,2026121948))
        assert np.array_equal(z['val_ids'],np.arange(2026122200,2026122232))
        def data(split):
            e = z[split+'_errors']
            assert np.isfinite(e).all()
            ok = (e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5)
            return z[split+'_trace'],labels(ok,4)
        return (*data('fit'),[z[f'fit_w{k}'] for k in (1,2,3)],*data('val'))


def push():
    def data(modes,n,stream,fit):
        noise = rng(stream).normal(size=(n,4,3))*p.SIGMA
        bank = p.generate_bank(modes)
        obs = bank[None,:,1,None,:3]+noise[:,None,:1]
        pos = bank[:,1:2,0]
        windows = []
        for k in (1,2,3):
            pos = (pos[:,:,None]+bank[:,None,:7,0]).reshape(len(modes),-1)
            if fit:
                window = np.tile(bank[:,:7,:3],(1,7**(k-1),1))
                windows.append((window[None]+noise[:,None,k,None,:])[...,None,:].astype('f4'))
        ok = np.abs(pos-.13)<=p.RADIUS
        y = labels(np.broadcast_to(ok,(n,*ok.shape)),7)
        if fit:
            return obs,y,windows
        return obs,y
    return (*data(p.MODES,128,160,True),*data(np.vstack([p.MODES,p.UNSEEN]),512,161,False))


def baselines(task,x,y,v):
    # Axes are reset, physical condition, sample and sensor.
    n,m = x.shape[:2]
    targets = np.concatenate(y,-1).astype(float)
    widths = np.cumsum([t.shape[-1] for t in y])[:-1]
    bank = targets.mean(0)
    def split(a):
        return np.split(a,widths,axis=-1)
    out = {'constant':split(np.broadcast_to(bank.mean(0),(*v.shape[:2],bank.shape[1])))}
    def ridge(train,val):
        a,b = train.reshape(n*m,-1),val.reshape(len(v)*v.shape[1],-1)
        mu,sd = a.mean(0),a.std(0).clip(1e-8)
        f = Ridge(alpha=10).fit((a-mu)/sd,targets.reshape(n*m,-1))
        return split(f.predict((b-mu)/sd).clip(0,1).reshape(*v.shape[:2],-1))
    out['ridge'] = ridge(x,v)
    if task=='walk':
        def rms(a):
            return np.log(np.sqrt((a**2).mean(-2)).clip(1e-8))
        out['last'] = ridge(x[:,:,-1],v[:,:,-1])
        out['rms'] = ridge(rms(x),rms(v))
        mu,sd = x.mean((0,1)),x.std((0,1)).clip(1e-8)
        a,b = ((t-mu)/sd for t in (x,v))
        centers = a.mean(0)
        inv = LedoitWolf().fit((a-centers).reshape(n*m,-1)).precision_
        d = (b[:,:,None]-centers).reshape(len(v),v.shape[1],m,-1)
        logp = -.5*((d@inv)*d).sum(-1)
    else:
        centers = p.generate_bank(p.MODES)[:,1,:3]
        logp = -.5*(((v-centers)/p.SIGMA)**2).sum(-1)
    out['filter'] = split(softmax(logp,axis=-1)@bank)
    return out


def metrics(pred,y):
    # Return one value per reset and physical setting.
    out = {}
    for k,(a,t) in enumerate(zip(pred,y,strict=True),1):
        assert a.shape==t.shape and np.isfinite(a).all()
        assert a.min()>=-1e-6 and a.max()<=1+1e-6
        out[f'brier{k}'] = np.square(a.astype(float)-t).mean(-1)
    best = pred[-1].argmax(-1)
    size = y[0].shape[-1]
    for k,t in enumerate(y,1):
        ok = np.take_along_axis(t,(best//size**(3-k))[...,None],axis=-1)[...,0]
        out['success' if k==3 else f'lost{k}'] = ok.astype(float) if k==3 else (~ok).astype(float)
    return np.stack(list(out.values()),-1)


METRICS = ['brier1','brier2','brier3','lost1','lost2','success']
