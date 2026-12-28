#!/usr/bin/env bash
# From the repository root. No simulator, network or sibling checkout.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
python -m unittest -v test_channels
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python channels.py "$out"
diff -r channels "$out"
echo 'Original binary decision channels reproduced on exposed 60 + 20 states.'
