"""Descriptive only. Disjoint reset partitions for both archives."""
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from pilot import rng
import json


def evaluate(inputs,target,n,stream,units):
    gen=rng(stream)
    m=len(target)-n
    weights=gen.multinomial(m,np.full(m,1/m),size=5000)/m
    y=target.reshape(len(target),-1,target.shape[-1])
    out={}
    for name,x in inputs.items():
        a=x.reshape(len(target),y.shape[1],-1)
        fit=a[:n].reshape(-1,a.shape[-1])
        scaler=StandardScaler().fit(fit)
        model=Ridge(alpha=10).fit(scaler.transform(fit),y[:n].reshape(-1,y.shape[-1]))
        pred=model.predict(scaler.transform(a[n:].reshape(-1,a.shape[-1]))).reshape(y[n:].shape)
        err=((pred-y[n:])**2).sum(-1).mean(1)
        boot=np.sqrt(weights@err)
        if not out:
            base=boot
        out[name]=dict(rmse=float(np.sqrt(err.mean())),delta_vs_first=np.quantile(boot-base,[.025,.975]).tolist())
    return dict(units=units,results=out)


def audit():
    a=np.load('research/contact-jepa/stream-fit.npz')
    pkt=a['packets']
    assert pkt.shape==(64,16,35)
    act=np.concatenate([np.eye(s)[a['actions'][...,i].astype(int)] for i,s in enumerate([4,10])],-1)
    def join(*args):
        return np.concatenate(args,-1)
    x=join(act,pkt)
    stream=evaluate(dict(pose=join(act,pkt[...,:4])[:,2:],rms=x[:,2:],
                         history=join(x[:,2:],x[:,1:-1],x[:,:-2])),
                    a['targets'][:,2:,-1,:2]*1000,48,140,'mm')
    raw=np.load('revision/prefix.npz')['trace']
    def rms(x):
        return np.log(np.sqrt((x*x).mean(-2)).clip(1e-8))
    prefix=evaluate(dict(last=raw[:,:,4],rms=rms(raw[:,:,:5]),ordered=raw[:,:,:5]),
                    rms(raw[:,:,5:]),48,141,'log RMS vector')
    return dict(stream=stream,prefix=prefix)


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
