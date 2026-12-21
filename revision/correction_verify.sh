#!/usr/bin/env bash
# Run with bash from the repository root.
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
out=${1:?Pass a fresh output directory}
mkdir "$out"
python revision/correction_score.py --out "$out"
python revision/correction_check.py "$out"
for file in correction_{timing,masks,geometry,rows,summary,changes}.csv correction.png; do
    cmp "revision/$file" "$out/$file"
    echo "Matched $file"
done
