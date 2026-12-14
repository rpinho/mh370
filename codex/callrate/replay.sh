set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
python3 trend.py
python3 rates.py
python3 check.py
shasum -a 256 -c SHA256SUMS
