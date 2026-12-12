#!/usr/bin/env bash
# Run from repository root with a new working directory. Supply the amendment
# 11 cache as argument two to skip reconstruction of the five frozen proposals.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=${1:?specify a new directory}
mkdir "$work"
cache=${2:-$work}
python revision/hybrid_physics.py "$work"
pids=()
for i in 0 1 2 3 4
do
  (
    if [ "$cache" = "$work" ]; then
      python revision/feedback_base.py push "$i" "$work"
    fi
    python revision/hybrid_plan.py "$i" "$work" "$cache"
    python revision/hybrid_support.py "$i" "$work" "$cache"
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python revision/hybrid_score.py "$work" "$work/hybrid.npz" > "$work/hybrid.json"
python revision/hybrid_support.py report "$work/hybrid.npz" "$work/hybrid_wide.npz" "$work" > "$work/hybrid_wide.json"
python - "$work" <<'PY'
from pathlib import Path
import numpy as np
import sys
for file in ['hybrid.npz','hybrid_wide.npz']:
    with np.load(Path(sys.argv[1])/file) as a,np.load(Path('revision')/file) as b:
        assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in b.files)
PY
cmp "$work/hybrid.json" revision/hybrid.json
cmp "$work/hybrid_wide.json" revision/hybrid_wide.json
python revision/hybrid_cross.py "$work/hybrid.npz" "$work/hybrid_wide.npz" > "$work/hybrid_cross.json"
python revision/hybrid_report.py "$work"
cmp "$work/hybrid_cross.json" revision/hybrid_cross.json
cmp "$work/HYBRID_TABLES.md" revision/HYBRID_TABLES.md
