"""Summarize JEPA-only streaming adaptation on fresh active resets."""
from pathlib import Path
import json
import sys
import numpy as np
from continuous import schedule, SEEDS, KEEP, RADIUS, ANGLE, COST
from evaluate import ci,pack,unpack
from stream_run import MODES

ALL = (*MODES,'normalized')


def read(src):
    return {str(s):{m:[json.loads((src/f'{s}-{i}-{m}.json').read_text())
                      for i in range(36000,36024)] for m in ALL} for s in SEEDS}


def compute(records):
    values = {k:[] for k in ALL}
    detail = {}
    for s in SEEDS:
        per_fit = records[str(s)]
        stats = {}
        for arm,runs in per_fit.items():
            def col(k):
                return np.array([[r[k] for r in run] for run in runs])
            q = 'blind' if arm=='blind' else 'full'
            assert all(row['gesture']==np.argmax(row['scores'][q]) for run in runs for row in run)
            assert col('utility').shape==(24,16)
            np.testing.assert_allclose(col('utility'),-col('distance')/RADIUS-col('yaw')/ANGLE
                                       -COST[col('gesture')]-5*(~col('upright')))
            np.testing.assert_allclose(col('belief').sum(2),1)
            np.testing.assert_allclose(col('prior')[:,1:],KEEP*col('belief')[:,:-1]+(1-KEEP)/48)
            if arm!='blind':
                assert all(a[0]==b[0] for a,b in zip(runs,per_fit['original']))
            extra = sum(int(r['gesture']%2==1 and np.argmax(r['scores']['blind'])%2==0)
                        for run in runs for r in run)
            values[arm].append(col('utility').mean(1))
            stats[arm] = dict(utility=col('utility').mean(),median_distance=np.median(col('nearest')[:,1:]),
                              max_dwell_mm=1000*col('distance').mean(),hits=int(col('hit').sum()),
                              falls=int((~col('upright')[:,-1]).sum()),rolls=int((col('gesture')%2).sum()),
                              extra=extra)
        detail[str(s)] = stats
    means = {k:np.mean(v,0) for k,v in values.items()}
    for k in ('original','blind','normalized'):
        means['adapted_minus_'+k] = means['adapted']-means[k]
    return dict(paired={k:ci(v) for k,v in means.items()},fits=detail)


if __name__ == '__main__':
    src,out = map(Path,sys.argv[1:])
    pack(out,'stream-routes.json.gz',dict(records=read(src),schedules=[schedule(i) for i in range(31000,31024)]))
    result = compute(unpack(out/'stream-routes.json.gz')['records'])
    (out/'stream-results.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(result)
