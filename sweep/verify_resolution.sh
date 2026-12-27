#!/usr/bin/env bash
# Optional arguments: original 2.5 ms and 1.25 ms held engineering packs, in that order.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
args=()
if (( $# == 2 )); then
    args=(--packs "$(realpath "$1")" "$(realpath "$2")")
elif (( $# != 0 )); then
    echo "Expected no arguments or two local diagnostic packs" >&2
    exit 2
fi
cd "$(dirname "$0")"
python -m unittest -v test_boundary test_resolution
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python resolution.py "${args[@]}" --out "$out/summary.csv"
cmp "$out/summary.csv" resolution/summary.csv
echo 'Resolution audit reproduced. No decision policy evaluated.'
