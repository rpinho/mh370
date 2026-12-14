set -eu
. ./setup.sh
python3 -Bu bank.py
python3 -B checks.py | diff - results.txt
shasum -a 256 -c SHA256SUMS
