"""Amendment 16. Archive replay and paired policy evaluation."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from window_data import CMD, SIGMA, channel, choices, decoder, joint, packets, rng
from window_analysis import predict, sweep


def collect(folder, dest):
    rows, errors = [], []
    for j in range(64):
        with np.load(folder/f'{j}.npz') as raw:
            assert raw['seed']==2026122400+j
            e = raw['errors']
            # Check bounds and consistency of shared prefixes from physical records.
            pose = raw['poses']
            assert np.isfinite(pose).all()
            assert np.array_equal(pose[...,3].min(-1),e[...,2])
            pre = pose[0,0,0,0,5:50]
            for a in range(3):
                start = 5 if a==0 else 0
                assert (pose[:,a,:,:,start:start+45]==pre).all()
                assert (pose[:,a,:,:,50:80]==pose[:,a,:,:1,50:80]).all()
                assert (pose[:,a,:,:,45:50]==pose[:,a,:1,:1,45:50]).all()
            errors.append(e)
            if j%16==15:
                np.savez_compressed(dest/f'calibration_errors{j-15}.npz',errors=np.stack(errors))
                errors.clear()
            valid = (e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5)
            rows.append(dict(history=raw['history'],signal=raw['signal'],hits=valid,seed=raw['seed']))
    np.savez_compressed(dest/'calibration.npz',**{k:np.stack([r[k] for r in rows]) for k in rows[0]})


def data(x,z,hit):
    # Duplicate member 1 for compatibility with the earlier two-family functions.
    # Only the first family is scored. No duplicate ever enters the denominator.
    return dict(first=np.arange(len(x))%4,x=x.reshape(len(x),-1),
                z=z[:,[0,1,1]],hit=hit[:,[0,1,1]])


def walk(folder,fit,dense):
    with np.load(folder/'calibration.npz') as r:
        sl = slice(0,32) if fit else slice(32,64)
        errs = []
        for j in range(0,64,16):
            with np.load(folder/f'calibration_errors{j}.npz') as raw:
                errs.append(raw['errors'])
        e = np.concatenate(errs)
        assert np.isfinite(e).all()
        np.testing.assert_array_equal(r['hits'],(e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5))
        assert np.array_equal(r['seed'],np.arange(2026122400,2026122464))
        k = 9 if dense else 4
        return data(r['history'][sl],r['signal'][sl].reshape(32,2,2,-1),
                    r['hits'][sl,...,:k,:k].reshape(32,2,3,-1))


def push(fit,dense):
    n = 512 if fit else 256
    pairs = [.96,.185]+rng(260+int(not fit)).uniform(-1,1,(n,2))*[.32,.09]
    pre = packets(pairs)
    pre = np.stack([pre[:,1],pre[np.arange(n),np.arange(n)%4]],1)
    x = pre+rng(262+int(not fit)).normal(size=pre.shape)*SIGMA
    gains = [1-.045/.13,1+.045/.13]
    laws = np.stack([packets(pairs/[g,1]) for g in gains],1)
    z = np.stack([laws[:,:,7],-laws[:,:,7]],2)
    ordinary = CMD[:7]
    if dense:
        ordered = ordinary[ordinary[:,0].argsort()]
        ordinary = np.vstack([ordinary,(ordered[1:]+ordered[:-1])/2])
    f,t = ordinary.T
    b = 9.81*pairs[:,1,None,None]
    a = np.maximum(0,abs(f)*np.array(gains)[:,None]/pairs[:,0,None,None]-b)
    k = .8
    v = -a*np.expm1(-k*t)/k
    coast = np.log1p(k*v/b)/k
    assert (t+coast<=2).all()
    dx = np.sign(f)*(a*(k*t+np.expm1(-k*t))/k**2+(v-b*coast)/k)
    np.testing.assert_allclose(dx[...,:7],laws[:,:,:7,0],atol=1e-14,rtol=0)
    i,j = np.triu_indices(len(t))
    d = pre[...,0].sum(1)[:,None,None]+np.concatenate([np.zeros((n,2,1)),z[...,0]],2)
    end = d[...,None]+(dx[:,:,i]+dx[:,:,j])[:,:,None,:]
    return data(x,z,abs(end-.13)<=.045)


def score(task,fit,val,writer,grid):
    bit = channel(val['z'],decoder(fit['z']),task)[:,0]
    hit = val['hit'][:,:2]
    q = joint(hit,bit)
    no,yes,b,f = choices(q)
    perfect = hit.any(-1).mean(1)
    ideal = (no==0)&(perfect[:,1:].max(1)>b[:,0]+.05)
    switch = (no==0)&(yes>0)
    assert np.all(~switch|ideal)
    for i in range(len(hit)):
        # Encode fixed-radius success as zero / unit error for independent
        # comparison against the archived finite-interval implementation.
        values = sweep((~hit[i]).astype(float),bit[i],.5)[3]
        assert values[0]==switch[i] and values[1]==ideal[i]
    for w in [0,1]:
        zero = joint(hit[:,[w,w]],bit[:,[w,w]])
        u,v,bu,fv = choices(zero)
        np.testing.assert_array_equal(u,v)
        np.testing.assert_allclose(bu,fv,atol=1e-14)
    direct = hit[:,:,0].astype(float)
    means = direct.mean(0)
    same = means.max(1).mean()-means.mean(0).max()
    state = direct.max(-1).mean(1)-direct.mean(1).max(-1)
    metrics = dict(switch=switch,perfect=ideal,refuse=yes==0,blind=no>0,
                   access=f.max(1)-b.max(1),paired_state=state,
                   direct_best=b[:,0],unreachable=~hit.any((1,2,3)))
    for method,group in predict(fit,val,task).items():
        for key,value in group.items():
            metrics[method+'_'+key]=value[:,0]
    for j in range(len(hit)):
        writer.writerow([task,grid,j,int(no[j]),int(yes[j]),*map(float,(x[j] for x in metrics.values()))])
    stats = {k:[float(x.mean()),float(x.std(ddof=1)/np.sqrt(len(x)))] for k,x in metrics.items()}
    avg = {k:v[0] for k,v in stats.items()}
    checks = dict(switch=avg['switch']>=.1,refuse=avg['refuse']>=.1,
                  transfer=avg['controls_gain']>=.1,same=same>=.1,
                  different=avg['controls_nonoverlap']==1,
                  baseline=.2<=avg['controls_single']<=.8,
                  access=avg['local_access']>=.01,sensor=avg['local_sensor']>0)
    return dict(n=len(hit),same_bank=float(same),pre_decoding=.5,stats=stats,
                failed=[k for k,v in checks.items() if not v])


def run(root,tasks):
    result = {}
    with (root/'calibration_rows.csv').open('w',newline='') as file:
        writer = csv.writer(file,lineterminator='\n')
        for task in tasks:
            result[task] = {}
            for dense in [False,True]:
                grid = 'fine' if dense else 'base'
                fit,val = [walk(root,t,dense) if task=='walk' else push(t,dense) for t in (True,False)]
                r = score(task,fit,val,writer,grid)
                result[task][grid] = r
                print(task,grid,r['failed'],round(r['same_bank']*100,2),
                      {k:round(v[0]*100,2) for k,v in r['stats'].items() if k in
                       ('switch','perfect','refuse','local_access','local_sensor','controls_gain','controls_single')})
    path = root/'calibration_rows.csv'
    path.write_text(','.join(['task','grid','row','denied','allowed',*r['stats']])+'\n'+path.read_text())
    (root/'calibration.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    dest = Path(sys.argv[1])
    if len(sys.argv)>2 and sys.argv[2]!='push':
        collect(Path(sys.argv[2]),dest)
    run(dest,['push'] if sys.argv[-1]=='push' else ['walk','push'])
