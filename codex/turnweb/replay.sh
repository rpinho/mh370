set -eu
python3 -B audit.py | diff - result.txt
shasum -a 256 -c SHA256SUMS
