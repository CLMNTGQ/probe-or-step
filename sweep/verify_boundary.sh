#!/usr/bin/env bash
# Run from the repository root with the archived score environment.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash verify.sh
python -m unittest -v test_boundary
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python opportunity.py "$out"
for name in opportunities contrasts crossings; do
    cmp "$out/$name.csv" "boundary/$name.csv"
done
echo 'Identity opportunity and packet-access diagnostics reproduced.'
