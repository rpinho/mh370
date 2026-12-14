set -eu
shasum -a 256 -c SHA256SUMS
python3 -B run.py | diff result.txt -
shasum -a 256 -c SHA256SUMS
