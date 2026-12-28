#!/usr/bin/env bash
# Frozen archive, no new trajectories or fitting.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
python -m unittest -v test_increment
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python increment.py "$work"
diff -r increment "$work"
echo 'Verified historical reading cutoffs, conditional exchanges, menu bounds and prices.'
