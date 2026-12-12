"""Replan from a common first command, before and after the sensor update."""
from itertools import product
import numpy as np
from scipy.special import softmax
from sklearn.covariance import LedoitWolf
from sklearn.linear_model import Ridge
from feedback_data import p


def predicted_choice(lp,table):
    # Avoid numerical noise for suffixes with exactly identical support labels.
    unique,index = np.unique(table.T,axis=0,return_index=True)
    order = index.argsort()
    return index[order][(softmax(lp,axis=1)@unique[order].T).argmax(-1)]


def pulse_filter(bank,a,v,w,update,table):
    out = []
    # Collapse duplicate binary columns once for stable first-index ties.
    indices = np.sort(np.unique(np.packbits(table.astype('u1'),axis=0).T,axis=0,return_index=True)[1])
    distinct = table[:,indices].copy()
    for start in range(0,len(v),64):
        ids = slice(start,start+64)
        def likelihood(x,mean):
            return -.5*np.square((x[:,None]-mean)/p.SIGMA).sum(-1)
        logp = likelihood(v[ids],bank[:,1,:3])
        if update:
            logp += likelihood(w[ids],bank[:,a,:3])
        out.append(indices[(softmax(logp,axis=1)@distinct).argmax(-1)])
    return np.concatenate(out)


def grid():
    low,high = p.MODES.min(0),p.MODES.max(0)
    axis = low+((np.arange(81)[:,None]+.5)/81)*(high-low)
    modes = np.array(list(product(*axis.T)))
    bank = p.generate_bank(modes)
    return modes,bank


def references(task,first,inputs):
    x,w,y,v,obs,_ = inputs
    n,m,size,tails = y.shape
    names = ['table','ridge0','ridge','filter0','filter']
    if task=='push':
        names.extend(['grid0','grid'])
        discrete = p.generate_bank(p.MODES)
        modes,bank = grid()
    out = {k:np.full(first.shape,255,dtype='u1') for k in names}
    for a in range(size):
        # Cache only reached state/action pairs across fits. The results of
        # other first actions never enter a given fit's decision.
        used = (first==a).any(0)
        if not used.any():
            continue
        tx,tv = x.reshape(n,m,-1).astype(float),v[used].reshape(used.sum(),-1).astype(float)
        wx,wv = w[:,:,a].reshape(n,m,-1),obs[used][:,a].reshape(used.sum(),-1)
        rates = y[:,:,a].mean(0)
        def save(key,choice):
            assert choice.shape==(used.sum(),)
            for i,f in enumerate(first):
                ids = f[used]==a
                out[key][i][f==a] = choice[ids]
        save('table',np.full(used.sum(),rates.mean(0).argmax()))
        for update in (False,True):
            train = np.concatenate([tx,wx],-1) if update else tx
            query = np.concatenate([tv,wv],-1) if update else tv
            mu,sd = train.mean((0,1)),train.std((0,1)).clip(1e-8)
            fit = (train-mu)/sd
            val = (query-mu)/sd
            tag = '' if update else '0'
            reg = Ridge(alpha=10).fit(fit.reshape(n*m,-1),y[:,:,a].reshape(n*m,-1).astype(float))
            save('ridge'+tag,reg.predict(val).clip(0,1).argmax(1))
            if task=='walk':
                centers = fit.mean(0)
                precision = LedoitWolf().fit((fit-centers).reshape(n*m,-1)).precision_
                delta = val[:,None]-centers
                lp = -.5*((delta@precision)*delta).sum(-1)
                save('filter'+tag,predicted_choice(lp,rates))
            else:
                save('filter'+tag,pulse_filter(discrete,a,tv,wv,update,rates))
                pos = (bank[:,1,0]+bank[:,a,0])[:,None,None]+bank[:,:7,0,None]+bank[:,None,:7,0]
                ok = (abs(pos.reshape(len(bank),-1)-.13)<=p.RADIUS).astype(float)
                save('grid'+tag,pulse_filter(bank,a,tv,wv,update,ok))
    assert all((choice<tails).all() for choice in out.values())
    return out
