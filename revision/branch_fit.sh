#!/usr/bin/env bash
# Use a fresh directory, optionally reusing the checked amendment 11 predictors.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=${1:?specify a new directory}
mkdir "$work"
cache=${2:-$work}
pids=()
for i in 0 1 2 3 4
do
  (
    for task in walk push
    do
      if [ "$cache" = "$work" ]; then
        python revision/feedback_base.py "$task" "$i" "$work"
      fi
      python revision/branch_train.py "$task" "$i" "$cache" "$work"
    done
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python revision/branch_score.py "$work" "$work/values.npz" > "$work/branches.json"
python revision/branch_check.py "$work/values.npz" > "$work/branch_check.json"
python - "$work" <<'PY'
from pathlib import Path
import numpy as np
import sys
a = np.load(Path(sys.argv[1])/'values.npz')
b = np.load('revision/branch_values.npz')
assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in b.files)
PY
cmp "$work/branches.json" revision/branches.json
cmp "$work/branch_check.json" revision/branch_check.json
