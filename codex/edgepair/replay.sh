set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 -B jobs.py
python3 -B test.py |diff - result.txt
shasum -a 256 -c SHA256SUMS
