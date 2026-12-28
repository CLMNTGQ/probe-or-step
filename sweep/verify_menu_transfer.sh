#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
python -m unittest -v test_menu_transfer
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python menu_transfer.py "$work"
diff -r menu_transfer "$work"
