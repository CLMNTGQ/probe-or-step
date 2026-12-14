#!/usr/bin/env bash
# Run with bash from any directory. Never overwrite the preserved outputs.
set -euo pipefail
cd "$(dirname "$0")"
out="$(mktemp -d)"
trap 'rm -rf -- "$out"' EXIT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLCONFIGDIR="$out/matplotlib" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum --check window_inputs.sha256
python - <<'PY'
import sys
import importlib.metadata as pkg
from pathlib import Path
assert sys.version_info[:2] == (3,12), sys.version
print(sys.version)
for line in Path('window_requirements.txt').read_text().splitlines():
    name, v = line.split('==')
    assert pkg.version(name) == v, (name, pkg.version(name), v)
PY
python recovery_window.py
python window_data.py
python window_analysis.py "$out"
python window_audit.py "$out"
python window_report.py "$out"
for file in window.json window_bounds.csv window_curves.csv.gz window_audit.json WINDOW_TABLES.md window.png
do
    cmp -- "$file" "$out/$file"
    printf 'Matched %s\n' "$file"
done
