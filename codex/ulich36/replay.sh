set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 test.py
python3 reach.py
python3 dense.py
shasum -a 256 -c SHA256SUMS
