set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 compare.py
python3 stress.py
python3 verify.py
shasum -a 256 -c SHA256SUMS
