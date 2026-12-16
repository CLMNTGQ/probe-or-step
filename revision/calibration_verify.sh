#!/usr/bin/env bash
# Run from repository root with a new output directory.
set -euo pipefail
out=${1:?Supply a new output directory}
mkdir "$out"
export PYTHONPATH="$PWD/revision:$PWD/experiments:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset PYTHONOPTIMIZE
case "${2:---archive}" in
  --simulate)
    export PYTHONPATH="${BAM:?}:$PYTHONPATH"
    : "${RL:?}" "${WALK:?}"
    mkdir "$out/rows"
    workers=${WORKERS:-8}
    pids=()
    for ((i=0;i<workers;i++)); do
      python revision/calibration_walk.py "$out/rows" "$i" "$workers" > "$out/$i.log" 2>&1 &
      pids+=("$!")
    done
    for pid in "${pids[@]}"; do wait "$pid"; done
    python revision/calibration.py "$out" "$out/rows"
    cmp revision/calibration.npz "$out/calibration.npz"
    for j in 0 16 32 48; do cmp "revision/calibration_errors$j.npz" "$out/calibration_errors$j.npz"; done
    ;;
  --archive)
    cp revision/calibration*.npz "$out/"
    python revision/calibration.py "$out"
    ;;
  *) exit 2 ;;
esac
python revision/calibration_check.py "$out"
python revision/calibration_report.py "$out"
for file in calibration.json calibration_rows.csv calibration_check.json CALIBRATION_TABLES.md calibration.png; do
    cmp "revision/$file" "$out/$file"
    echo "Matched $file"
done
