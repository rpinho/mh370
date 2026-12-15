set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 -B ocean.py
python3 -B verify.py
cmp verified.csv "$MH_ROOT/poweredjoin/verified.csv"
shasum -a 256 -c SHA256SUMS
