"""Independent dynamics, branch alignment and pre-observation decision checks."""
import numpy as np
from scipy.integrate import solve_ivp
import torch
from hybrid_physics import grid,physics,nominal,p,COHORTS,MODELS,LOW,HIGH
from hybrid_plan import CONTROLS,PAIR,choose,samples,after


def numerical(m,mu,f,t,beta):
    sign = np.sign(f)
    a = abs(f)/m-9.81*mu
    if a<=0:
        return np.zeros(3)
    def run(force):
        return lambda _,v:[v[1],force/m-9.81*mu-beta*v[1]]
    def stop(_,v):
        return v[1]
    stop.terminal = True
    args = dict(rtol=1e-11,atol=1e-13)
    driven = solve_ivp(run(abs(f)),(0,t),[0,0],**args).y[:,-1]
    coast = solve_ivp(run(0.),(0,2-t),driven,events=stop,**args)
    assert coast.status==1
    return sign*np.array([coast.y[0,-1],driven[1]/t,-driven[1]/coast.t[-1]])


def checks():
    pairs = grid(6)[::7]
    n = 0
    for b in (0.,.8,1.6):
        actual = physics(pairs,b)
        for i,(m,mu) in enumerate(pairs):
            for j,(f,t) in enumerate(p.COMMANDS):
                assert np.allclose(numerical(m,mu,f,t,b),actual[i,j],rtol=1e-8,atol=1e-9)
                n += 1
    print(n,'ODE comparisons passed')
    x = torch.tensor(pairs,dtype=torch.float64,requires_grad=True)
    assert np.allclose(nominal(x).detach().numpy(),physics(pairs,0))
    assert torch.autograd.gradcheck(nominal,x)
    density = physics(grid(21),.8)
    packet = density[::22,1]
    for a in range(7):
        x,w = packet,density[::22,a]
        j,k,forecast,lp,yes = choose(density,a,x,w,samples(64))
        saved = forecast.copy()
        for z in [density[::22,7],np.zeros_like(x)]:
            after(lp,density,z,yes)
            assert np.array_equal(forecast,saved)
        assert np.isfinite(forecast).all()
        assert np.allclose(choose(density,a,x,w,samples(64))[2],saved)
    with np.load('revision/hybrid.npz') as data,np.load('revision/hybrid_wide.npz') as wide:
        assert np.all((data['inside']>LOW)&(data['inside']<HIGH))
        assert np.all(((data['outside']<LOW)|(data['outside']>HIGH)).any(1))
        count = 0
        for tag,beta in COHORTS.items():
            modes = data['inside' if tag=='interior' else 'outside']
            packet = physics(modes,beta)
            u = data[tag+'_first']
            for record,n,b in [(data,n,b) for n,b in CONTROLS]+[(wide,43,64)]:
                assert np.array_equal(record[tag+'_first'],u)
                for name in MODELS:
                    key = f'{tag}_{name}' if n==43 else f'{tag}_{n}_{b}_{name}'
                    s = record[key+'_suffix']
                    hits = record[key+'_hit']
                    actions = PAIR[s]
                    f,r,c = np.indices(s.shape[:-1])
                    before = packet[r,1,0]+packet[r,u[f,r,c],0]
                    for slot in range(3):
                        v,w = actions[...,slot,0],actions[...,slot,1]
                        end = before+(packet[r,7,0] if slot else 0)+packet[r,v,0]+packet[r,w,0]
                        assert np.array_equal(abs(end-.13)<=p.RADIUS,hits[...,slot])
                        count += end.size
        print(count,'terminal branch checks passed')
        for tag in COHORTS:
            for n,b in CONTROLS:
                if n==21 and b==64:
                    continue
                prev = data[f'{tag}_21_64_jepa_forecast'][:,:8,:4,:2]
                if n==21:
                    assert np.allclose(prev,data[f'{tag}_{n}_{b}_jepa_forecast'][...,:2])
    print('derivatives, splits, action pairing and packet isolation passed')


if __name__=='__main__':
    checks()
