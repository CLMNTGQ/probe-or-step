#!/usr/bin/env bash
# Historical archive only, no simulator or policy update.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
python -m unittest -v test_launch
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python launch.py "$work"
diff -r launch "$work"
echo 'Verified conditional permutations, contact timing and historical price comparisons.'
