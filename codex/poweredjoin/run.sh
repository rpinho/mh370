set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" SINGLE="$(cd "${2:-${1:-..}/singlefuel}" && pwd)" OPENBLAS_NUM_THREADS=1
python3 -Bu join.py
python3 -Bu adaptive.py
shasum -a 256 -c SHA256SUMS
