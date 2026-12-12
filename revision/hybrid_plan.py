"""Finite posterior, prospective measurement integration and held-back pulse replay."""
import sys
from pathlib import Path
import numpy as np
from scipy.special import ndtri,softmax
from scipy.stats import qmc
import torch
from hybrid_physics import grid,physics,MODELS,COHORTS,p,rng
from consequence_train import Predictor
from consequence_data import push

PRICE = .05
# Equal displacement for permutations. Keep the first lexicographic representative.
PAIR = np.array([(j,k) for j in range(7) for k in range(j,7)])
CONTROLS = [(21,64),(21,128),(41,64),(41,128)]


def proposal(cache,i):
    snapshot = torch.load(cache/f'push{i}.pt',map_location='cpu',weights_only=True)
    model = Predictor(3,7,True)
    model.load_state_dict(snapshot['model'])
    model.eval()
    x = push()[0]
    mu,sd = x.mean((0,1,2)),x.std((0,1,2))
    @torch.no_grad()
    def first(packet):
        inp = torch.tensor((packet-mu)/sd,dtype=torch.float32).reshape(-1,1,3)
        scores = torch.cat([model(b)[0][-1] for b in inp.split(64)])
        return (scores.sigmoid().argmax(-1)//49).numpy().reshape(packet.shape[:-1])
    assert np.array_equal(first(push()[3][:,:,0]),snapshot['first'].numpy())
    return first


def samples(count):
    u = qmc.Sobol(4,scramble=True,seed=int(rng(209).integers(2**31))).random_base2(7)[:count]
    return u[:,0],ndtri(u[:,1:])


def table(bank,a,probe):
    start = bank[:,1,0]+bank[:,a,0]
    if probe:
        start = start+bank[:,p.PROBE,0]
    end = start[:,None]+bank[:,PAIR[:,0],0]+bank[:,PAIR[:,1],0]
    return (abs(end-.13)<=p.RADIUS).astype(float)


def posterior(x,w,bank,a):
    def logp(y,k):
        return -.5*np.square((y[:,None]-bank[:,k])/p.SIGMA).sum(-1)
    return logp(x,1)+logp(w,a)


def decision(scores):
    # Stable ties for plans with identical outcomes on all posterior support.
    top = scores.max(1)
    return (scores>=top[:,None]-1e-13).argmax(1),top


def anticipate(lp,packet,outcomes,draws):
    # Integrate over synthetic readings *before* revealing the actual packet.
    prior = softmax(lp,axis=1)
    u,eta = draws
    cdf = prior.cumsum(1)
    cdf[:,-1] = 1.
    idx = np.array([np.searchsorted(row,u,side='right') for row in cdf])
    mu = packet/p.SIGMA
    obs = mu[idx]+eta[None]
    logits = obs@mu.T
    logits += (lp-.5*(mu*mu).sum(1))[:,None,:]
    logits -= logits.max(2,keepdims=True)
    np.exp(logits,out=logits)
    logits /= logits.sum(2,keepdims=True)
    return (logits@outcomes).max(2).mean(1)


def choose(bank,a,x,w,draws):
    lp = posterior(x,w,bank,a)
    weights = softmax(lp,axis=1)
    no = table(bank,a,False)
    yes = table(bank,a,True)
    plain,direct = decision(weights@no)
    blind,hidden = decision(weights@yes)
    if draws is None:
        return plain,blind,None,lp,yes
    expected = anticipate(lp,bank[:,p.PROBE],yes,draws)
    return plain,blind,np.stack([direct,hidden,expected],1),lp,yes


def after(lp,bank,z,yes):
    likelihood = -.5*np.square((z[:,None]-bank[:,p.PROBE])/p.SIGMA).sum(2)
    return decision(softmax(lp+likelihood,axis=1)@yes)[0]


def contexts(truth,noise,first):
    a = first(truth[:,None,1]+noise[:,:,0])
    row = np.arange(len(truth))[:,None]
    x = truth[:,None,1]+noise[:,:,0]
    w = truth[row,a]+noise[:,:,1]
    z = truth[:,None,p.PROBE]+noise[:,:,2]
    return a,x,w,z


def evaluate(bank,truth,context,count):
    first,x,w,z = context
    shape = first.shape
    suffix = np.full((*shape,3),255,dtype='u1')
    hit = np.zeros_like(suffix,bool)
    gain = np.zeros((*shape,3))
    draws = samples(count) if count else None
    for a in range(7):
        r,c = np.where(first==a)
        if not len(r):
            continue
        direct,probe = table(truth,a,False),table(truth,a,True)
        for start in range(0,len(r),32):
            rows = r[start:start+32],c[start:start+32]
            plain,blind,forecast,lp,yes = choose(bank,a,x[rows],w[rows],draws)
            if forecast is not None:
                gain[rows] = forecast
            # This counterfactual is read only after the decision scores are fixed.
            informed = after(lp,bank,z[rows],yes)
            suffix[rows] = np.stack([plain,blind,informed],1)
            hit[rows] = np.stack([direct[rows[0],plain],probe[rows[0],blind],
                                  probe[rows[0],informed]],1)
    assert suffix.max()<len(PAIR) and np.isfinite(gain).all()
    return dict(suffix=suffix,hit=hit,forecast=gain)


def run(i,folder,cache):
    first = proposal(cache,i)
    data = np.load(folder/'models.npz')
    out = {}
    def save(prefix,vals):
        out.update({prefix+'_'+k:v for k,v in vals.items()})
    prior = physics(grid(81),0)
    truth = physics(p.UNSEEN,0)
    ctx = contexts(truth,np.broadcast_to(data['repeat'],(4,512,3,3)),first)
    save('repeat',dict(first=ctx[0],**evaluate(prior,truth,ctx,0)))
    for cohort,beta in COHORTS.items():
        modes = data['inside' if cohort=='interior' else 'outside']
        truth = physics(modes,beta)
        ctx = contexts(truth,data['noise'],first)
        out[cohort+'_first'] = ctx[0]
        for n,b in CONTROLS:
            full = (n,b)==CONTROLS[0]
            subset = ctx if full else tuple(v[:8,:4] for v in ctx)
            for name in MODELS:
                if name=='exact':
                    bank = physics(grid(n),beta)
                elif name in ('scalar','nominal'):
                    bank = data[name+str(n)]
                else:
                    bank = data[f'{name}{i}_{n}']
                result = evaluate(bank,truth if full else truth[:8],subset,b)
                save(f'{cohort}_{n}_{b}_{name}',result)
        print(i,cohort,'done',flush=True)
    np.savez_compressed(folder/f'fit{i}.npz',**out)


if __name__=='__main__':
    run(int(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
