"""Aggregate paired uninterrupted missions by reset, retaining each deadline."""
import json
import sys
from pathlib import Path
import numpy as np


def summarize(directory):
    data = [json.loads((directory / f"{seed}.json").read_text()) for seed in range(28000, 28024)]
    rng = np.random.default_rng(128)
    indices = rng.integers(len(data), size=(5000, len(data)))
    report = {}
    for switch in ("False", "True"):
        rows = [reset[switch] for reset in data]
        methods = {}
        history = np.array([r["history"]["hits"] for r in rows])
        for method in rows[0]:
            hits = np.array([r[method]["hits"] for r in rows])
            delta = (history - hits).sum(1)
            methods[method] = dict(
                hits=hits.sum(0).tolist(),
                mean_distance=np.mean([r[method]["error"] for r in rows], axis=0).tolist(),
                upright=sum(r[method]["upright"] for r in rows),
                changed_first=sum(r[method]["actions"][0][0] != r["history"]["actions"][0][0]
                                  for r in rows),
                changed_trajectory=sum(r[method]["actions"] != r["history"]["actions"] for r in rows),
                history_minus_method=float(delta.mean()),
                interval=np.quantile(delta[indices].mean(1), [.025, .975]).tolist())
        report[switch] = methods
    return report


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
