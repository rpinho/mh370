set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" PYTHONDONTWRITEBYTECODE=1
python3 blank.py
python3 verify.py
python3 records.py
python3 pair.py
shasum -a 256 -c SHA256SUMS
