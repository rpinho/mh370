set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
python3 runpf.py
python3 verify.py
shasum -a 256 -c SHA256SUMS
