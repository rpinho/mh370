set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 inner.py
if test -f check.py; then python3 check.py; fi
if test -f SHA256SUMS; then shasum -a 256 -c SHA256SUMS; fi
