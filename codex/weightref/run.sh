set -eu
shasum -a 256 -c SHA256SUMS
t=$(mktemp)
trap 'rm -f "$t"' EXIT
python3 -B check.py > "$t"
diff -u results.txt "$t"
