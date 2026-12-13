#!/usr/bin/env bash
# From the repository root. Supply a new directory and optionally --refit or --simulate.
set -euo pipefail
out=${1:?supply a fresh output directory}
mode=${2:---archive}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
case "$mode" in
  --simulate)
    bash revision/fork_walk.sh "$out" "${WORKERS:-4}"
    PYTHONPATH="${BAM:?}:${PYTHONPATH:-}" python revision/fork_replay.py "${RL:?}" "${WALK:?}" "$out/fork_walk.npz"
    ;;
  --refit|--archive)
    mkdir "$out"
    cp revision/fork_walk.npz "$out/"
    ;;
  *) echo "Use --archive, --refit or --simulate" >&2; exit 2 ;;
esac
for task in walk push
do
  if [[ "$mode" == --archive ]]; then
    cp "revision/fork_${task}_values.npz" "$out/"
  else
    python revision/fork_fit.py "$task" "$out"
  fi
done
python - "$out" <<'PY'
from pathlib import Path
import numpy as np
import sys
for file in ['fork_walk.npz', 'fork_walk_values.npz', 'fork_push_values.npz']:
    with np.load(Path(sys.argv[1])/file) as a, np.load(Path('revision')/file) as b:
        assert set(a.files) == set(b.files)
        for k in a.files:
            np.testing.assert_array_equal(a[k], b[k], err_msg=file+' '+k)
PY
python revision/fork_check.py "$out"
python revision/fork_score.py "$out" > "$out/fork.json"
python revision/fork_report.py "$out" "$out"
for name in fork.json FORK_TABLES.md fork_contexts.csv fork.png
do
  cmp "$out/$name" "revision/$name"
done
