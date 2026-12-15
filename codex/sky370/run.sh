set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -Bu sky.py
shasum -a 256 -c SHA256SUMS
