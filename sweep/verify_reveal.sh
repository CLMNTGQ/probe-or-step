#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
bash verify_radius.sh
python -m unittest -v test_reveal
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python reveal.py "$out"
for name in cells summary goals shared; do
    cmp "reveal/$name.csv" "$out/$name.csv"
done
echo 'All four oracle tables match byte for byte.'
python -m unittest -v test_packet
python packet.py "$out"
for name in packet calibration selector; do
    cmp "packet/$name.csv" "$out/$name.csv"
done
echo 'The packet, selector and calibration tables match byte for byte.'
