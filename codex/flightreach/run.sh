set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" OPENBLAS_NUM_THREADS=1
python3 -Bu window.py
shasum -a 256 -c SHA256SUMS
