set -eu
python3 -B inspect_region.py | diff - result.txt
shasum -a 256 -c SHA256SUMS
