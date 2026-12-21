#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
work=${1:?Use a work directory outside sweep}
assets=${ASSETS:-.probe-sweep-cache/assets}
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1
bash sweep/fetch.sh "$assets"
python sweep/integrate.py --assets "$assets" --out "$work/raw" --jobs "${JOBS:-4}"
mkdir -p "$work/results"
python sweep/physical.py "$work/raw/compact" "$work/results"
python sweep/decision.py "$work/raw/compact" "$work/results"
python sweep/audit.py "$work/raw/compact" "$work/results"
for f in physical exact contexts frontier summary reliability coarsening; do cmp "$work/results/$f.csv" "sweep/results/$f.csv"; done
