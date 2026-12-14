set -eu
python3 -B check.py "${1:-..}"
shasum -a 256 -c SHA256SUMS
