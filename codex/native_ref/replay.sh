set -eu
python3 -B check.py > results.txt
python3 -B dark.py > dark.txt
shasum -a 256 -c SHA256SUMS
