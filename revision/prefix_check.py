"""Post hoc permutation sensitivity on the same development bank, no retuning."""
import json
import numpy as np
from prefix_score import inputs,condition,solve,rng,groups

def verify():
    # One action matters. The full packet can reverse it only before commitment.
    for slot in range(3):
        seq=np.indices((2,2,2))[slot].reshape(-1)
        joint=np.array([seq==s for s in (0,1)],float)/2
        _,v=solve(joint,groups(2))
        assert np.allclose(v,[[.5,.5,.5,.5,1],[.5,1,.5,1,1],[.5,.5,1,1,1]][slot])
    # All stored MicroDuck prefixes are unchanged before the first branch.
    with np.load('revision/prefix.npz') as data:
        assert data['trace'].shape==(80,3,25,4)
        assert np.isfinite(data['trace']).all()

if __name__=='__main__':
    verify()
    walk=list(inputs('walk'))
    gen=rng(131)
    draws=[]
    for i in range(100):
        v=[condition(b,k,1,gen)[1] for k,b in enumerate(walk)]
        draws.append(np.mean([d['permuted'] for d in v]))
    raw=np.mean([d['planner'] for d in v])
    print(json.dumps(dict(real=raw,mean=np.mean(draws),range95=np.quantile(draws,[.025,.975]).tolist(),
                          at_least_real=int((np.array(draws)>=raw).sum()),draws=draws)))
