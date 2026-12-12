"""Align three policies plus an identical-motion blind control."""
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from feedback_data import load,p,rng

PRICE = np.array([0.,0.,.05])
OPTIONS = ['keep','correct','probe','blind']


def raw(task):
    x,w,y,v,z,t = load(task)
    if task=='walk':
        with np.load('revision/consequences.npz') as old,np.load('revision/branches.npz') as new:
            def data(split,x,w,y):
                n,m,size,tails = y.shape
                errors = new[split+'_errors']
                ok = (errors[...,0]<=.01)&(errors[...,1]<=np.deg2rad(10))&(errors[...,2]>=.5)
                out = dict(x=x,w=w,y=y,probe=new[split+'_extra'],yp=ok)
                if split=='fit':
                    out.update(v2=old['fit_w2'].reshape(n,m,size,size,5,4),
                               v3=old['fit_w3'].reshape(n,m,size,tails,5,4),
                               p2=new['fit_second'],p3=new['fit_third'])
                return out
            return data('fit',x,w,y),data('val',v,z,t)
    def pulse(x,w,y,modes,stream):
        bank = p.generate_bank(modes)
        n,m,size,tails = y.shape
        noise = rng(stream).normal(size=(n,1,1,1,3))*p.SIGMA
        probe = bank[None,:,None,p.PROBE,None,:3]+noise
        probe = np.broadcast_to(probe,(n,m,size,1,3)).copy()
        initial = bank[:,1,0,None]+bank[:,:size,0]+bank[:,p.PROBE,0,None]
        pos = initial[:,:,None,None]+bank[:,None,:size,None,0]+bank[:,None,None,:size,0]
        ok = abs(pos.reshape(m,size,tails)-.13)<=p.RADIUS
        out = dict(x=x,w=w,y=y,probe=probe,yp=np.broadcast_to(ok,y.shape))
        if stream==190:
            # Pulse responses depend on the command and mode. Every slot starts at rest.
            noise = rng(160).normal(size=(n,4,3))*p.SIGMA
            for k,count in [(2,size),(3,tails)]:
                packet = bank[None,:,None,np.arange(count)%size,None,:3]
                values = packet+noise[:,None,k,None,None,None,:]
                values = np.broadcast_to(values,(n,m,size,count,1,3))
                out['v'+str(k)] = out['p'+str(k)] = values
        return out
    return pulse(x,w,y,p.MODES,190),pulse(v,z,t,np.vstack([p.MODES,p.UNSEEN]),191)


def ridge(a,b,y):
    mu,sd = a.mean(0),a.std(0).clip(1e-8)
    return Ridge(alpha=10).fit((a-mu)/sd,y.astype(float)).predict((b-mu)/sd).clip(0,1)


def readers(fit,val):
    # Each first command has a reader. Only its own chosen row will be used.
    n,_,size,_ = fit['y'].shape
    def slots(d):
        return np.full((*d['y'].shape[:-1],3),-1,dtype=int)
    train,test = slots(fit),slots(val)
    def apply(dst,query,tr,ev):
        assert np.all(dst[ev]==-1)
        for a in range(size):
            def signals(data,rows):
                cols = [data['x'][rows],data['w'][rows,:,a],data['probe'][rows,:,a]]
                return [z.reshape(-1,np.prod(z.shape[2:])).astype(float) for z in cols]
            s,q = signals(fit,tr),signals(query,ev)
            for k,(key,width) in enumerate([('y',2),('yp',3),('yp',2)]):
                labels = fit[key][tr,:,a].reshape(-1,size**2)
                pred = ridge(np.hstack(s[:width]),np.hstack(q[:width]),labels)
                dst[ev,:,a,k] = pred.argmax(-1).reshape(len(ev),-1)
    ids = np.arange(n)
    for k in range(4):
        apply(train,fit,ids[ids%4!=k],ids[ids%4==k])
    apply(test,val,ids,np.arange(len(val['x'])))
    assert train.min()>=0 and test.min()>=0
    return train,test


def inherited(task,i,folder,fit):
    import torch
    from consequence_train import Predictor
    base = torch.load(Path(folder)/f'{task}{i}.pt',map_location='cpu',weights_only=True)
    x = fit['x']
    size = fit['y'].shape[-2]
    model = Predictor(x.shape[-1],size,True)
    model.load_state_dict(base['model'])
    mu,sd = x.mean((0,1,2)),x.std((0,1,2)).clip(1e-8)
    inputs = torch.tensor((x-mu)/sd,dtype=torch.float32).flatten(0,1)
    with torch.no_grad():
        plan = torch.cat([model(b)[0][-1].sigmoid().argmax(-1) for b in inputs.split(64)]).numpy()
    plan = plan.reshape(x.shape[:2])
    with np.load('revision/feedback.npz') as prev:
        first = prev[task+'_first'][i].astype(int)
        assert np.array_equal(first,base['first'].numpy())
        return (plan//size**2,plan%size**2),(first,prev[task+'_keep'][i].astype(int))


def assemble(d,read,original):
    a,keep = original
    r,c = np.indices(a.shape)
    size = d['y'].shape[2]
    correct,probe,blind = np.moveaxis(read[r,c,a],-1,0)
    # The sensor-dependent suffix is deliberately excluded from descriptions.
    plans = np.stack([keep,correct,blind],-1)
    history = np.concatenate([d['x'],d['w'][r,c,a]],axis=-2)
    labels = np.stack([d[key][r,c,a,k] for key,k in
                       [('y',keep),('y',correct),('yp',probe),('yp',blind)]],-1)
    out = dict(history=history,action=a,plans=plans,labels=labels,realized=probe,
               feasible=np.stack([d[key][r,c,a].any(-1) for key in ('y','yp')],-1))
    if 'v2' in d:
        windows = []
        for label,suffix in [('v',keep),('v',correct),('p',probe)]:
            parts = [d[label+'2'][r,c,a,suffix//size],d[label+'3'][r,c,a,suffix]]
            if label=='p':
                parts.insert(0,d['probe'][r,c,a])
            windows.append(np.concatenate(parts,-2))
        out['future'] = windows
    return out


def build(task,folder,only=None):
    fit,val = raw(task)
    train,test = readers(fit,val)
    for i in (range(5) if only is None else [only]):
        orig,old = inherited(task,i,folder,fit)
        yield assemble(fit,train,orig),assemble(val,test,old)
