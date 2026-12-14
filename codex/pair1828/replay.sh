set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
python3 pair.py
if test -f SHA256SUMS;then shasum -a 256 -c SHA256SUMS;fi
