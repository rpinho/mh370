set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)" JOIN="$(cd "${2:-${1:-..}/poweredjoin}" && pwd)" OPENBLAS_NUM_THREADS=1
python3 -Bu passive.py
shasum -a 256 -c SHA256SUMS
