set -eu
shasum -a 256 -c SHA256SUMS
testfile=$(mktemp)
trap 'rm -f "$testfile"' EXIT
python3 -B audit.py >"$testfile"
diff -u CHECK.txt "$testfile"
