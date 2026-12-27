#!/usr/bin/env bash
# Cycle 04. Verify the archive and rebuild the results without a simulator or sibling repo.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS.switch
bash verify_reveal.sh
python -m unittest -v test_switch test_menu test_break_even test_price_intervals
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python switch.py "$out"
python audit_switch.py "$out"
python menu.py "$out"
python attribution.py --out "$out/attribution.csv"
python ceiling.py "$out/ceiling.csv"
python break_even.py "$out/break_even"
diff -r break_even "$out/break_even"
echo "Break-even counts and cases reproduced."
python price_intervals.py "$out/price_intervals"
diff -r price_intervals "$out/price_intervals"
echo "Continuous price intervals and identity tables reproduced."
for path in switch/*.csv attribution.csv ceiling.csv; do
    cmp "$path" "$out/${path##*/}"
done
echo 'The correction, all-pairs, matching, oracle and three-option tables match byte for byte.'
