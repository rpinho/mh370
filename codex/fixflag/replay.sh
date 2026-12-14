set -eu
python3 -B check.py
python3 -B packed.py
shasum -a 256 -c SHA256SUMS
