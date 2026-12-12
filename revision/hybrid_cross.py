"""Cross only the extra-pulse choice and the continuation rule. No refit."""
import json
import sys
import numpy as np
from hybrid_plan import MODELS,COHORTS
from hybrid_score import policy,crossed


def attribution(a,b,tag,key):
    p = f'{tag}_21_64_{key}'
    q = f'{tag}_{key}'
    assert np.array_equal(a[tag+'_first'],b[tag+'_first'])
    old = policy(a[p+'_hit'],a[p+'_forecast'])
    new = policy(b[q+'_hit'],b[q+'_forecast'])
    def combine(buyer,reader):
        return np.where(buyer['take'],reader['always'],reader['never'])
    nn,nw,wn,ww = [combine(x,y) for x in (old,new) for y in (old,new)]
    assert np.array_equal(nn,old['utility']) and np.array_equal(ww,new['utility'])
    choice = .5*((wn-nn)+(ww-nw))
    reader = .5*((nw-nn)+(ww-wn))
    assert np.allclose(choice+reader,ww-nn)
    interval = crossed(32,210)
    def paired(x):
        return interval(x.mean(2))
    return dict(cells=[100*z.mean() for z in (nn,nw,wn,ww)],
                changed=np.mean(old['take']!=new['take']),
                choice=paired(choice),continuation=paired(reader),
                interaction=paired(ww-nw-wn+nn))


if __name__=='__main__':
    with np.load(sys.argv[1]) as a,np.load(sys.argv[2]) as b:
        out = {t:{k:attribution(a,b,t,k) for k in MODELS} for t in COHORTS}
    print(json.dumps(out,indent=2,allow_nan=False))
