"""Integrity checks for the archived paired interventions."""
from pathlib import Path
import sys
import json
import numpy as np
from aggregate import aggregate

root = Path(sys.argv[1])
for name, start in [('duck', 29000), ('independent', 30000)]:
    data = json.loads((root/(name+'.json')).read_text())
    assert list(map(int, data['records'])) == list(range(start, start+24))
    assert aggregate(data['records']) == data['summary']
    for episode in data['records'].values():
        for arm in episode.values():
            for run in arm.values():
                assert len(run['actions']) == 8 and all(g == 2 for g, _ in run['actions'])
                assert np.all(np.array(run['tight']) <= run['hits'])
p = json.loads((root/'push.json').read_text())
for condition, models in p['cases'].items():
    for rule, metrics in models.items():
        fixed = p['cases']['stable'][rule]
        for metric, n in [('score', 2), ('gate', 4), ('mae', 4), ('prior', 3)]:
            np.testing.assert_allclose(metrics[metric]['mean'][:n], fixed[metric]['mean'][:n])
        y = metrics['score']['mean']
        np.testing.assert_allclose(metrics['late']['mean'], y[-1]-y[1])
        assert np.array(p['forecast'][rule]).shape == (3, 2, 3, 8)
d = json.loads((root/'delay.json').read_text())
for model in d.values():
    assert len(model['cases']) == 6
    gain_skip, gain_test, chosen, test, skip = model['pooled']['mean']
    np.testing.assert_allclose([gain_skip, gain_test], [chosen-skip, chosen-test])
print('All paired checks passed.')
