#!/usr/bin/env bash
# Run from the repository root. Supply a new directory.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=${1:?specify a new directory}
mkdir "$work"
pids=()
for i in 0 1 2 3 4
do
  (
    for task in walk push
    do
      python revision/feedback_base.py "$task" "$i" "$work"
      python revision/feedback_train.py "$task" "$i" "$work"
    done
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python revision/feedback_score.py "$work" "$work/feedback.npz" > "$work/feedback.json"
python revision/feedback_check.py "$work/feedback.npz" > "$work/feedback_check.json"
python - "$work" <<'PY'
from pathlib import Path
import numpy as np
import sys
a = np.load(Path(sys.argv[1])/'feedback.npz')
b = np.load('revision/feedback.npz')
assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in b.files)
PY
cmp "$work/feedback.json" revision/feedback.json
cmp "$work/feedback_check.json" revision/feedback_check.json
