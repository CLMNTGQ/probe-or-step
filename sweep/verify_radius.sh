#!/usr/bin/env bash
# Run from the repository root in the frozen archive environment.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash verify_boundary.sh
python -m unittest -v test_radius
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python radius.py "$out"
for name in intervals radii repeats; do
    cmp "$out/$name.csv" "geometry/$name.csv"
done
echo 'The three geometric diagnostics match byte for byte.'
