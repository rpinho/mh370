set -eu
python3 -B sensitivity.py | diff - results.txt
shasum -a 256 -c SHA256SUMS
