#!/usr/bin/env bash
# Run from either checkout, without external assets or a second checkout.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -c 'import sys; sys.exit(int(not __debug__))'
sha256sum --quiet -c SHA256SUMS
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python physical.py bank "$out"
python decision.py bank "$out"
cp results/models.csv "$out/"
python - "$out/decisions.npz" <<'PY'
import sys
import numpy as np
with np.load(sys.argv[1]) as a, np.load('results/decisions.npz') as b:
    assert set(a.files)==set(b.files)
    for k in a.files:
        np.testing.assert_array_equal(a[k],b[k])
PY
python audit.py bank "$out"
python joint.py "$out" "$out"
for file in "$out"/*.csv; do
    cmp "$file" "results/${file##*/}"
done
echo 'Frozen score, independent checks and joint grid reproduced.'
