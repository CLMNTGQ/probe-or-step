#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="${BAM:?}:${PYTHONPATH:-}"
out=${1:?use a new path}
mkdir "$out"
workers=${2:-4}
pids=()
for ((i=0;i<workers;i++))
do
    python revision/fork_walk.py "${RL:?}" "${WALK:?}" "$out" "$i" "$workers" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python revision/fork_walk.py "$RL" "$WALK" "$out"
