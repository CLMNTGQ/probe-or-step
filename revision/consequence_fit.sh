#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=${1:?specify a new directory}
mkdir "$work"
for task in push walk
do
  pids=()
  for i in 0 1 2 3 4
  do
    python revision/consequence_train.py "$task" "$i" "$work/$task$i.npz" &
    pids+=("$!")
  done
  for pid in "${pids[@]}"; do wait "$pid"; done
done
