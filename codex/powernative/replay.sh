set -eu
python3 -B audit.py | diff - results.txt
cmp mapped.csv "${1:-..}/powerwater/mapped.csv"
shasum -a 256 -c SHA256SUMS
