import json
import sys
from pathlib import Path
import numpy as np
from experiment import paired


def aggregate(records):
    output = {}
    for mode in ('False', 'True'):
        by_rule = {}
        for rule in next(iter(records.values()))[mode]:
            data = [v[mode][rule] for v in records.values()]
            err = np.array([d['error'] for d in data])
            assert all(d['hits'][:2] == v['False'][rule]['hits'][:2] and
                       d['error'][:2] == v['False'][rule]['error'][:2]
                       for d, v in zip(data, records.values()))
            if rule == 'latest':
                base = err
            by_rule[rule] = dict(error=paired(err), overall=paired(err.mean(1, keepdims=True)),
                vs_latest=paired((err-base).mean(1, keepdims=True)),
                late_vs_latest=paired((err-base)[:, 2:].mean(1, keepdims=True)),
                gates=np.mean([d['gates'] for d in data], 0).tolist(),
                hits=int(np.sum([d['hits'] for d in data])), tight=int(np.sum([d['tight'] for d in data])),
                falls=sum(not d['upright'] for d in data))
        for label in ('original_adaptive', 'original_slow', 'slow'):
            if label in by_rule:
                diff = np.array([np.subtract(v[mode]['adaptive']['error'], v[mode][label]['error'])
                                 for v in records.values()])
                by_rule['adaptive']['vs_'+label] = paired(diff.mean(1, keepdims=True))
        output[mode] = by_rule
    return output


if __name__ == '__main__':
    start = int(sys.argv[2])
    records = {i: json.loads((Path(sys.argv[1])/f'{i}.json').read_text()) for i in range(start, start+24)}
    print(json.dumps(dict(summary=aggregate(records), records=records)))
