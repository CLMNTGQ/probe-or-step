"""Integrity checks and post hoc comparison with equal pulse physics."""
import json
import sys
import numpy as np
from scipy.special import softmax
from branch_data import raw,readers,assemble,rng,p
from feedback_references import grid


def verify(task,f):
    train,val = raw(task)
    _,r = readers(train,val)
    n,m,size,tails = val['y'].shape
    with np.load('revision/feedback.npz') as prev:
        for i in range(5):
            first = prev[task+'_first'][i].astype(int)
            keep = prev[task+'_keep'][i].astype(int)
            d = assemble(val,r,(first,keep))
            for key in ('plans','realized','action','labels','feasible'):
                assert np.array_equal(d[key],f[task+'_'+key][i])
            # Substitute a different measured response / plan only after commitment.
            # The prior candidate descriptions must stay identical.
            changed = r.copy()
            changed[...,1] = (changed[...,1]+1)%tails
            control = assemble(val,changed,(first,keep))
            for key in ('history','action','plans'):
                assert np.array_equal(d[key],control[key])
            assert not np.any(d['realized']==control['realized'])
            same = d['plans'][...,0]==d['plans'][...,1]
            assert np.array_equal(d['labels'][...,0][same],d['labels'][...,1][same])
            # The immediate correction reproduces the previous full-feedback ridge plan.
            assert np.array_equal(d['plans'][...,1],prev[task+'_ridge'][i])
    # Zero-price perfect and uninformative selector controls.
    ideal = np.eye(3)
    assert np.array_equal((ideal-[0.,0.,.05]).argmax(-1),np.arange(3))
    assert np.all((np.ones((3,3))-[0.,0.,.05]).argmax(-1)==0)
    return val


def pulse_control(val,first):
    modes,bank = grid()
    out = np.full((*first.shape,2),-1,dtype=int)
    for a in range(7):
        used = (first==a).any(0)
        if not used.any():
            continue
        x,w,z = val['x'][used][:,0],val['w'][used][:,a,0],val['probe'][used][:,a,0]
        before = bank[:,1,0]+bank[:,a,0]+bank[:,p.PROBE,0]
        pos = before[:,None,None]+bank[:,:7,None,0]+bank[:,None,:7,0]
        table = (abs(pos.reshape(len(bank),-1)-.13)<=p.RADIUS).astype(float)
        idx = np.sort(np.unique(np.packbits(table.astype('u1'),axis=0).T,axis=0,return_index=True)[1])
        targets = table[:,idx].copy()
        actions = []
        for j in range(0,len(x),64):
            def logp(packet,command):
                return -.5*(((packet[j:j+64,None]-bank[:,command,:3])/p.SIGMA)**2).sum(-1)
            lp = logp(x,1)+logp(w,a)
            def plan(scores):
                return idx[(softmax(scores,axis=1)@targets).argmax(-1)]
            actions.append(np.stack([plan(lp),plan(lp+logp(z,p.PROBE))],1))
        choices = np.concatenate(actions)
        for i,u in enumerate(first):
            out[i][u==a] = choices[u[used]==a]
    assert out.min()>=0 and out.max()<49
    _,ii,jj = np.indices(first.shape)
    hit = np.take_along_axis(val['yp'][ii,jj,first],out,axis=-1).astype(float)
    with np.load('revision/feedback.npz') as prev:
        assert np.array_equal(first,prev['push_first'])
        no_extra = val['y'][ii,jj,first,prev['push_grid']].astype(float)
    gen = rng(199)
    starts = gen.multinomial(512,np.full(512,1/512),size=5000)/512
    fits = gen.multinomial(5,np.full(5,.2),size=5000)/5
    def report(sl):
        def paired(delta):
            diff = 100*delta[:,:,sl].mean(-1)
            boot = ((starts@diff.T)*fits).sum(-1)
            return [diff.mean(),*np.quantile(boot,[.025,.975])]
        return dict(raw=hit[:,:,sl].mean((0,1,2)).tolist(),by_setting=hit[:,:,sl].mean((0,1)).tolist(),
                    sensor_points=paired(hit[...,1]-hit[...,0]),
                    no_extra=no_extra[:,:,sl].mean(),no_extra_by_setting=no_extra[:,:,sl].mean((0,1)).tolist(),
                    blind_minus_no_extra=paired(hit[...,0]-.05-no_extra),
                    probe_minus_no_extra=paired(hit[...,1]-.05-no_extra))
    return dict(familiar=report(slice(0,4)),shift=report(slice(4,8)))


if __name__=='__main__':
    with np.load(sys.argv[1]) as f:
        verify('walk',f)
        v = verify('push',f)
        bank = p.generate_bank(np.vstack([p.MODES,p.UNSEEN]))
        for i in range(7):
            for j in range(7):
                for k in range(7):
                    pos = bank[:,[1,i,p.PROBE,j,k],0].sum(1)
                    assert np.array_equal(v['yp'][0,:,i,j*7+k],abs(pos-.13)<=p.RADIUS)
        print(json.dumps(pulse_control(v,f['push_action']),indent=2))
