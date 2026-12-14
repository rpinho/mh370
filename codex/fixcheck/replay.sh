set -eu
python3 -B checks.py
python3 -B audit.py
shasum -a 256 -c SHA256SUMS
