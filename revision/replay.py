"""Offline checks for 30fc84e. No network, model fitting on test, or simulator."""
from pathlib import Path
import csv, gzip, json, zipfile, ast, runpy
from collections import Counter, defaultdict
import numpy as np
from scipy.spatial import cKDTree

R = Path("research")
out = {}

def read(name):
    p = R / name
    with (gzip.open if name.endswith('.gz') else open)(p, 'rt') as f:
        return list(csv.DictReader(f)) if '.csv' in name else json.load(f)

def extract(path, names, **env):
    # Load only the named analysis functions. Skip simulator and plotting dependencies.
    p = Path("experiments") / (path + ".py")
    tree = ast.parse(p.read_text())
    tree.body = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in names]
    env.update(np=np, csv=csv, gzip=gzip, json=json)
    exec(compile(tree, str(p), "exec"), env)
    return env

def ci(x, seed, strat=False, n=5000):
    x = np.array(x)
    rng = np.random.default_rng(seed)
    ids = (np.hstack([i+rng.integers(8, size=(n,8)) for i in (0,8,16)]) if strat
           else rng.integers(len(x), size=(n,len(x))))
    return [float(x.mean()), *np.quantile(x[ids].mean(1), [.025,.975]).tolist()]

def close(a,b):
    np.testing.assert_allclose(a,b,rtol=1e-10,atol=1e-12)

def replay_routes():
    for neural, folder in enumerate(['active-route/', 'contact-jepa/']):
        data = read(folder+'routes.json.gz')
        assert len(data['schedules'])==24
        assert [sum(a!=b for a,b in zip(s,s[1:])) for s in data['schedules']]==[0]*8+[2]*16
        rec = data['records']
        fits = ['11','29','47'] if neural else ['']
        forks = read(folder+('replays' if neural else 'forks')+'.json.gz')
        seed0 = 32000 if neural else 31000
        vals, counts = {}, {}
        def stats(runs):
            def col(field):
                return np.array([[r[field] for r in run] for run in runs])
            u, g = col('utility'), col('gesture')
            assert u.shape == (24,16)
            close(u,-col('distance')/.08-col('yaw')/np.deg2rad(20)-.03*(g%2)-5*(~col('upright')))
            close(col('hit'), (col('upright') & (col('distance')<=.08) & (col('yaw')<=np.deg2rad(20))).astype(int))
            f,b = (col(k).argmax(-1) for k in ('full','blind'))
            return u.mean(1), [int((g%2).sum()),int(col('hit').sum()),int((f!=b).sum()),
                            int(((f%2==1)&(b%2==0)).sum()),int(((f%2==0)&(b%2==1)).sum())]
        for k,runs in rec.items():
            vals[k],counts[k] = stats(runs)
        out[folder+'rolls hits changes extra avoided'] = counts
        if not neural:
            for k in ['walk','roll','blind','latent_blind','latent_latest']:
                ref = 'latent_full' if k.startswith('latent') else 'full'
                out[folder+k] = ci(vals[ref]-vals[k],8821,True)
                close(out[folder+k],read(folder+'summary.json')[k]['vs_arm'])
            changes = [(i,t) for i,s in enumerate(data['schedules']) for t in range(1,16) if s[t]!=s[t-1]]
            out['switches and rolls'] = [len(changes)]+[sum(rec['full'][i%m][t]['gesture']%2 for i,t in changes) for m in (24,8)]
            out['one block later'] = [sum(rec['full'][i%m][t+1]['gesture']%2 for i,t in changes) for m in (24,8)]
            res = read(folder+'resolution.json')['latent_full']
            sets = [set(map(tuple,res[str(n)])) for n in (12,24,36)]
            out['grid total and retained'] = [[len(s),len(s&sets[0])] for s in sets]
            smooth = {'':read(folder+'smooth.json.gz')}
        else:
            smooth = read(folder+'extra-smooth.json.gz')
            smooth['11'] = {a:rec['smooth_'+a] for a in ('full','blind')}
            fixed = read(folder+'fixed.json.gz')
            full = np.mean([vals['jepa'+s+'_full'] for s in fits],0)
            for k,x in [('anticipation',np.mean([vals['jepa'+s+'_blind'] for s in fits],0)),
                        ('vs_direct',np.mean([vals['direct'+s+'_full'] for s in fits],0)),
                        ('vs_linear',vals['linear_full']),('vs_labelled',vals['labelled_full']),
                        ('vs_fixed',np.mean([stats(fixed[s])[0] for s in fits],0))]:
                out[k] = ci(full-x,5151,True)
                saved = (read(folder+'results.json')['contrasts'][k] if k!='vs_fixed'
                         else read(folder+'controls.json')['jepa_minus_fixed'])
                close(out[k],[saved['mean'],*saved['ci95']])
            out['fit gains'] = [float((vals['jepa'+s+'_full']-vals['jepa'+s+'_blind']).mean()) for s in fits]
            out['old gain'] = ci(vals['original_full']-vals['original_blind'],5151,True)
            replan(rec)
        out[folder+'live smooth extra'] = [stats(smooth[s]['full'])[1][3] for s in fits]
        out[folder+'live gain'] = ci(np.mean([stats(smooth[s]['full'])[0]-stats(smooth[s]['blind'])[0]
                                             for s in fits],0),5151 if neural else 8821,True)
        diff = {k:defaultdict(list) for k in ('erase','walk')}
        lag = Counter()
        for s in fits:
            for i,run in enumerate(rec['jepa'+s+'_full' if neural else 'latent_full']):
                for t,r in enumerate(run):
                    if r['gesture']%2==0 or np.argmax(r['blind'])%2: continue
                    if not neural: assert (i+seed0,t) in sets[0]
                    for k in diff:
                        key = 'fork-'+(s+'-' if neural else '')+f'{seed0+i}-{t}-{k}'
                        branch = forks.pop(key)
                        assert r['prior']==branch[0]['prior']
                        assert branch[0]['gesture']==(r['gesture'] if k=='erase' else np.argmax(r['blind']))
                        pairs = list(zip(run[t:t+6],branch))
                        assert len(pairs)==min(6,16-t)
                        diff[k][i].append(sum(a['utility']-b['utility'] for a,b in pairs))
                        if k=='erase':
                            lag[next((str(j) for j,(a,b) in enumerate(pairs) if any(a[v]!=b[v] for v in ('gesture','follow'))),'none')]+=1
        assert not forks
        out[folder+'lag'] = dict(lag)
        out[folder+'starts'] = len(diff['walk'])
        for k,v in diff.items():
            out[folder+'fork '+k] = ci([np.mean(v[i]) for i in sorted(v)],81 if neural else 413)

def replan(rec):
    # Read fixed contiguous little-endian arrays directly, without unpickling.
    # Storage IDs and shapes are specific to the three pinned checkpoints.
    for seed in ('11','29','47'):
        key = 'jepa'+seed
        with zipfile.ZipFile(R/f'contact-jepa/weights/{key}.pt') as z:
            channel = np.frombuffer(z.read(key+'/data/33'),'<f8').reshape(4,4,4)
            reward = np.frombuffer(z.read(key+'/data/34'),'<f8').reshape(16,4,4,10)
        close(channel.sum(-1),1)
        runs = rec[key+'_full']
        grid = np.array([(a,b,c,12-a-b-c) for a in range(13) for b in range(13-a)
                         for c in range(13-a-b)])/12
        tree = cKDTree(grid)
        def solve(blind, smooth):
            ch = channel.copy()
            if blind: ch[1::2] = .25
            def prepare(p):
                joint = p[:,None,None,:]*ch.transpose(0,2,1)[None]
                prob = joint.sum(-1)
                post = joint/prob[...,None]
                nxt = post @ (.85*np.eye(4)+.15/4)
                if not smooth:
                    return prob,post,tree.query(nxt)[1][...,None],1.
                y = np.cumsum(nxt,-1)[...,:3]*12
                u = y%1
                order = np.argsort(-u,axis=-1,kind='stable')
                w = -np.diff(np.take_along_axis(u,order,-1),axis=-1,prepend=1.,append=0.)
                steps = np.eye(3)[order].cumsum(-2)
                v = np.floor(y)[...,None,:]+np.pad(steps,((0,0),(0,0),(0,0),(1,0),(0,0)))
                idx = tree.query(np.diff(v,axis=-1,prepend=0.,append=12.)/12)[1]
                close((grid[idx]*w[...,None]).sum(-2),nxt)
                return prob,post,idx,w
            def q(t,parts,future):
                prob,post,idx,w = parts
                now = np.einsum('bgoc,cga->bgoa',post,reward[t]).max(-1)
                return (prob*(now+(w*future[idx]).sum(-1))).sum(-1)-[0,.03,0,.03]
            cache = np.zeros((17,len(grid)))
            parts = prepare(grid)
            for _ in range(5):
                cache[:-1] = [q(t,parts,cache[t+1]).max(-1) for t in range(16)]
            scores = np.stack([q(t,prepare(np.array([r[t]['prior'] for r in runs])),cache[t+1])
                               for t in range(16)],axis=1)
            if not smooth:
                close(scores,[[r['blind' if blind else 'full'] for r in run] for run in runs])
            return scores
        masks = []
        for smooth in (False,True):
            a,b = [solve(blind,smooth) for blind in (False,True)]
            if not smooth:
                close(a.argmax(-1),[[r['gesture'] for r in run] for run in runs])
            masks.append((a.argmax(-1)%2==1)&(b.argmax(-1)%2==0))
        m,n = masks
        counts = [int(x.sum()) for x in (m,n,m&n)]
        close(counts,[read('contact-jepa/controls.json')['counts'][seed][k] for k in ('extra','smooth','shared')])
        out['matched '+key] = counts
        out['event ids '+key] = [[32000+int(i),int(t)] for i,t in zip(*np.where(n))]

def memory():
    paired = extract('sequential_pushing/experiment',['paired'])['paired']
    aggregate = extract('two_timescale/aggregate',['aggregate'],paired=paired)['aggregate']
    for name in ['duck','independent']:
        data = read('two-timescale/'+name+'.json')
        records = data['records']
        assert len(records)==24 and aggregate(records)==data['summary']
        for mode,group in data['summary'].items():
            for k,s in group.items():
                out[f'{name} {mode} {k} cm hits falls'] = [100*s['overall']['mean'][0],s['hits'],s['falls']]
                if 'adaptive' in k:
                    a = np.array([v[mode][k]['gates'] for v in records.values()])[:,4]
                    out[f'{name} {mode} {k} gate min mean max n>.99'] = [float(a.min()),float(a.mean()),float(a.max()),int((a>.99).sum())]
            if mode=='True' and name=='independent':
                for k in ('vs_latest','vs_original_adaptive'):
                    d = group['adaptive'][k]
                    out[k] = (100*np.array([d['mean'][0],*d['ci95'][0]])).tolist()

if __name__=='__main__':
    memory()
    replay_routes()
    print(json.dumps(out,indent=2))
