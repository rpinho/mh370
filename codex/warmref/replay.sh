set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
early="${2:-$MH_ROOT/logonshift}"
python3 -B early.py "$early" | diff - early.txt
python3 -B final.py | diff - final.txt
shasum -a 256 -c SHA256SUMS
