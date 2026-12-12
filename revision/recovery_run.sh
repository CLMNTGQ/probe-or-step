#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="${BAM:?}:${PYTHONPATH:-}"
work=$(mktemp -d)
pids=()
for i in 0 1 2 3 4 5 6 7
do
  python revision/recovery_generate.py "${RL:?}" "${WALK:?}" "$i" "$work/$i.npz" &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python - "$work" "${1:?specify a fresh output file}" <<'PY'
import sys
import numpy as np
shards=[np.load(f'{sys.argv[1]}/{i}.npz') for i in range(8)]
bank={k:np.concatenate([s[k] for s in shards]) for k in shards[0].files}
order=bank['seeds'].argsort()
assert np.array_equal(bank['seeds'][order],np.arange(2026121900,2026121996))
with open(sys.argv[2],'xb') as f:
    np.savez_compressed(f,**{k:v[order] for k,v in bank.items()})
PY
