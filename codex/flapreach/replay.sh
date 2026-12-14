set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python ref.py
python -u run.py "${1:-..}"
shasum -a 256 -c SHA256SUMS
