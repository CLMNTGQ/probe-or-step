"""Integrity checks for the learning rule, deployment path and archived decisions."""
from pathlib import Path
import json
import sys
import numpy as np
import torch

from network import EMA, SEEDS, ContactPredictor, FIT, bank, train
from controller import ContactWorld
from evaluate import unpack, report
from controls import controls
from sensitivity import summary
from route import schedule


def learning():
    torch.manual_seed(321)
    m = ContactPredictor('jepa')
    x = torch.randn(10,4,35)
    y = torch.randn(10,4,10,3,4)
    t = m.targets(y)
    assert t.shape==(10,4,10,3,16) and not t.requires_grad
    ids = torch.arange(10)
    yhat = m(x[:,0],ids%4)
    assert yhat.shape==(10,10,3,16)
    m.loss(x,y,t,ids,ids%4).backward()
    assert all(v.grad is None for v in m.teacher.parameters())
    assert all(v.grad is not None and torch.isfinite(v.grad).all()
               for v in m.parameters() if v.requires_grad)
    slow = next(m.teacher.parameters())
    old = slow.clone()
    with torch.no_grad():
        next(m.pose.parameters()).add_(1.)
    m.update_teacher()
    torch.testing.assert_close(slow,old+(1-EMA))
    # No target tensor or target encoder is consulted at decision time.
    yhat = m(x[:,0],ids%4)
    with torch.no_grad():
        for v in m.teacher.parameters():
            v.fill_(float('nan'))
    torch.testing.assert_close(m(x[:,0],ids%4),yhat)


def validate(out,old):
    obj = unpack(out/'routes.json.gz')
    assert obj['schedules']==[[list(c) for c in schedule(31000+i)] for i in range(24)]
    r = obj['records']
    assert len(r)==15
    arch = unpack(old)['records']
    combined = dict(r,old_labelled_full=arch['full'],old_linear_full=arch['latent_full'])
    assert report(combined)==json.loads((out/'results.json').read_text())
    banks = unpack(out/'fixed.json.gz')
    assert controls(out/'weights',out,banks)==json.loads((out/'controls.json').read_text())
    extra = unpack(out/'extra-smooth.json.gz')
    extra['11'] = {k:r['smooth_'+k] for k in ('full','blind')}
    assert summary(extra)==json.loads((out/'sensitivity.json').read_text())
    events = json.loads((out/'audit.json').read_text())['events']
    replay = unpack(out/'replays.json.gz')
    triggers = {(s,i+32000,t) for s in SEEDS for i,run in enumerate(r[f'jepa{s}_full'])
                for t,v in enumerate(run) if v['gesture']%2==1 and np.argmax(v['blind'])%2==0}
    assert triggers=={(v['fit'],v['seed'],v['t']) for v in events}
    assert len(replay)==2*len(triggers)
    for event in events:
        s,i,t = event['fit'],event['seed'],event['t']
        base = r[f'jepa{s}_full'][i-32000][t:t+6]
        for kind in ('walk','erase'):
            seq = replay[f'fork-{s}-{i}-{t}-{kind}']
            assert len(seq)==len(base) and seq[0]['prior']==base[0]['prior']
            if kind=='erase':
                assert seq[0]['belief']==base[0]['prior'] and seq[0]['signal']==base[0]['signal']
                assert seq[0]['gesture']==base[0]['gesture']
            else:
                assert seq[0]['gesture']==np.argmax(base[0]['blind'])
            np.testing.assert_allclose(event[kind],sum(a['utility']-b['utility'] for a,b in zip(base,seq)))
    for mode in ('jepa','fixed','direct'):
        for seed in SEEDS:
            model = ContactWorld(out/'weights'/f'{mode}{seed}.pt')
            np.testing.assert_allclose(model.channel.sum(-1),1)
            assert np.isfinite(model.rewards).all()
            assert np.isfinite(model.forecast(0,np.full(4,.25))).all()


if __name__ == '__main__':
    out,old = map(Path,sys.argv[1:3])
    learning()
    validate(out,old)
    if len(sys.argv)>3:
        x,y,_ = bank(Path(sys.argv[3]),20000,24)
        ref = ContactWorld(out/'weights'/'jepa11.pt').net
        new,_ = train(x[:FIT],y[:FIT],'jepa',11)
        for k,v in ref.state_dict().items():
            torch.testing.assert_close(new.state_dict()[k],v)
        print('Reproduced JEPA fit 11.')
    print('All checks passed.')
