#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="${BAM:?}:${PYTHONPATH:-}"
work=$(mktemp -d)
pids=()
for i in 0 1 2 3 4 5 6 7
do
  python revision/consequence_generate.py "${RL:?}" "${WALK:?}" "$i" "$work/$i.npz" &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python - "$work" "${1:?specify a fresh output file}" <<'PY'
import sys
import numpy as np
shards=[np.load(f'{sys.argv[1]}/{i}.npz') for i in range(8)]
bank={k:np.stack([s[k] for s in shards],axis=1).reshape(-1,*shards[0][k].shape[1:]) for k in shards[0].files}
assert bank['val_w3'].shape==(32,4,64,5,4)
assert np.array_equal(bank['fit_errors'],np.load('revision/recovery.npz')['errors'][:48,:2])
bank.update(fit_ids=np.arange(2026121900,2026121948),val_ids=np.arange(2026122200,2026122232))
with open(sys.argv[2],'xb') as f:
    np.savez_compressed(f,**bank)
PY
