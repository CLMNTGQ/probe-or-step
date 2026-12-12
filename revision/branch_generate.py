"""Insert the short pivot, preserve actual motion and actuator history."""
import sys
import contextlib
from pathlib import Path
import numpy as np
from recovery_generate import sim, COMMANDS
from consequence_generate import TAU


def sample(b,archive,split,j):
    seed = int(archive[split+'_ids'][j])
    state = b.reset(seed)
    origin = state[0].xpos[b.root,:2].copy()
    rot = state[0].xmat[b.root].reshape(3,3)
    yaw = np.arctan2(rot[1,0],rot[0,0])
    basis = np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    tau = TAU[:2] if split=='fit' else TAU
    extra,second,third,errors = [],[],[],[]
    for s,t in enumerate(tau):
        b.m.geom_solref[b.floor] = [t,1]
        b.restore(state)
        approach,trace = b.run((.2,0,0),25)
        assert np.array_equal(trace.astype('f4'),archive[split+'_trace'][j,s])
        root = b.snapshot()
        for u,cmd in enumerate(COMMANDS):
            b.restore(root)
            a,w = b.run(cmd,20)
            assert np.array_equal(w[-5:].astype('f4'),archive[split+'_w1'][j,s,u])
            pivot,packet = b.run(sim.FIRST['probe'],5)
            extra.append(packet)
            fork = b.snapshot()
            for v in COMMANDS:
                b.restore(fork)
                c,z = b.run(v,30)
                second.append(z[-5:])
                last = b.snapshot()
                for r in COMMANDS:
                    b.restore(last)
                    d,y = b.run(r,30)
                    third.append(y[-5:])
                    hold,_ = b.run((0,0,0),25)
                    xy = ((hold[-10:,:2]-origin)@basis).round(8)
                    angle = hold[-10:,2]-yaw
                    angle = np.arctan2(np.sin(angle),np.cos(angle)).round(8)-np.deg2rad(25)
                    errors.append([np.linalg.norm(xy-[.15,.04],axis=1).max(),
                                   np.abs(np.arctan2(np.sin(angle),np.cos(angle))).max(),
                                   min(h[:,3].min() for h in (approach,a,pivot,c,d,hold))])
    def sensor(x):
        return np.array(x,dtype='f4').reshape(len(tau),4,-1,5,4)
    return dict(extra=sensor(extra)[:,:,0],second=sensor(second),third=sensor(third),
                errors=np.array(errors).reshape(len(tau),4,16,3))


if __name__=='__main__':
    rl,walk,worker,dest = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        b = sim.Bench(Path(rl).resolve(),Path(walk).resolve())
    i = int(worker)
    with np.load('revision/consequences.npz') as raw:
        archive = {k:raw[k] for k in raw.files if k.endswith(('ids','trace','w1'))}
    if i<0:
        sample(b,archive,'fit',0)
        print('matched original fork')
        sys.exit()
    bank = {}
    for split,n in [('fit',48),('val',32)]:
        rows = []
        for j in range(i,n,8):
            rows.append(sample(b,archive,split,j))
            print(split,j,flush=True)
        for k in rows[0]:
            bank[split+'_'+k] = np.stack([r[k] for r in rows])
    np.savez_compressed(dest,**bank)
