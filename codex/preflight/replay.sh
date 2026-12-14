set -eu
python3 -B ground.py > results.txt
shasum -a 256 -c SHA256SUMS
