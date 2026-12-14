set -eu
(python3 -B check.py && python3 -B map.py) | diff - result.txt
shasum -a 256 -c SHA256SUMS
