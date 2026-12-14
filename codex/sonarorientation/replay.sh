set -eu
(python3 -B test.py && python3 -B axes.py) | diff -u results.txt -
shasum -a 256 -c SHA256SUMS
