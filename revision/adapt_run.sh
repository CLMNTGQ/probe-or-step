#!/usr/bin/env bash
# From the repository root. Use a fresh path for outputs.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=${1:?supply a new temporary directory}
mkdir "$out"
python revision/adapt_laws.py "$out"
for i in 0 1 2 3 4
do
    python revision/feedback_base.py push "$i" "$out"
    python revision/adapt_plan.py "$out" "$out" "$i"
done
python revision/adapt_plan.py "$out"
python revision/adapt_check.py "$out/adapt.npz"
python revision/adapt_score.py "$out/adapt.npz" > "$out/adapt.json"
python - "$out" <<'PY'
from pathlib import Path
import numpy as np
import sys
with np.load(Path(sys.argv[1])/'adapt.npz') as a, np.load('revision/adapt.npz') as b:
    assert set(a.files) == set(b.files)
    for k in a.files:
        assert np.array_equal(a[k], b[k]), k
PY
cmp "$out/adapt.json" revision/adapt.json
