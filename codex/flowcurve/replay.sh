set -eu
export MH_ROOT="${1:-..}"
export PYTHONDONTWRITEBYTECODE=1
python3 compare.py
shasum -a 256 -c SHA256SUMS
