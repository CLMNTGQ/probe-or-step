#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="${BAM:?}:${PYTHONPATH:-}"
work=$(mktemp -d)
pids=()
for i in 0 1 2 3 4 5 6 7
do
  python revision/prefix_generate.py "${RL:?}" "${WALK:?}" "$i" "$work/$i.npz" &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python - "$work" "${1:?specify a fresh output file}" <<'PY'
import sys
import numpy as np
shards=[np.load(f'{sys.argv[1]}/{i}.npz') for i in range(8)]
bank={k:np.stack([s[k] for s in shards],axis=1).reshape(-1,*shards[0][k].shape[1:]) for k in shards[0].files}
assert bank['trace'].shape==(80,3,25,4)
rms=np.sqrt(np.mean(bank['trace']**2,axis=2))
assert np.allclose(rms[:48],np.load('revision/recovery.npz')['x'][:48])
assert np.allclose(rms[48:],bank['x'])
with open(sys.argv[2],'xb') as f:
    np.savez_compressed(f,**bank)
PY
