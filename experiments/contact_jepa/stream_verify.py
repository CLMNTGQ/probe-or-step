"""Recompute paired results, event counts and loss components from stored trajectories."""
from pathlib import Path
import json
import sys
import numpy as np
from evaluate import unpack,ci
from continuous import schedule,SEEDS,COST,RADIUS,ANGLE
from continuous_report import analyse
from stream_report import ALL,compute
from stream_checks import checks
from adapt_replay import summarize


def components(runs):
    measures = {}
    for arm in ALL:
        def col(key):
            return np.array([[[r[key] for r in run] for run in runs[str(s)][arm]] for s in SEEDS])
        metrics = dict(position=col('distance')/RADIUS,yaw=col('yaw')/ANGLE,
                       rolls=COST[col('gesture')],falls=5*(~col('upright')),cost=-col('utility'))
        np.testing.assert_allclose(metrics['cost'],sum(metrics[k] for k in ('position','yaw','rolls','falls')))
        measures[arm] = {k:v.mean((0,2)) for k,v in metrics.items()}
    lower = measures['adapted']
    ref = measures['original']
    gain = {k:ci(ref[k]-lower[k]) for k in ref}
    idx = np.hstack([i+np.random.default_rng(5151+i).integers(8,size=(5000,8)) for i in (0,8,16)])
    ratios = 1-lower['cost'][idx].mean(1)/ref['cost'][idx].mean(1)
    return dict(relative_reduction=1-lower['cost'].mean()/ref['cost'].mean(),
                ci95=np.quantile(ratios,[.025,.975]).tolist(),savings=gain,
                raw={arm:dict(yaw_deg=float(np.rad2deg(v['yaw'].mean()*ANGLE)),
                              distance_mm=float(v['position'].mean()*1000*RADIUS),
                              rolls=round(v['rolls'].mean()*1152/.03)) for arm,v in measures.items()})


if __name__ == '__main__':
    root = Path(sys.argv[1])
    read = lambda k: json.loads((root/(k+'.json')).read_text())
    original = unpack(root/'continuous.json.gz')
    data = unpack(root/'stream-routes.json.gz')
    assert data['schedules']==original['schedules']==[[list(c) for c in schedule(31000+i)] for i in range(24)]
    assert analyse(original,root/'weights')==read('continuous')
    runs = data['records']
    assert compute(runs)==read('stream-results')
    assert summarize(runs,unpack(root/'adapt-replay.json.gz'))==read('adapt-replay')
    assert checks(root/'weights',root)==read('stream-checks')
    report = components(runs)
    print(report)
    (root/'components.json').write_text(json.dumps(report,indent=2))
