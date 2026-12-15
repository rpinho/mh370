set -eu
export BASE="$(cd "${1:-..}" && pwd)"
export MH_ROOT="$BASE"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
export SO="$(mktemp -d)/walk.so"
trap 'rm -f "$SO"; rmdir "$(dirname "$SO")"' EXIT
c++ -std=c++17 -O3 -shared -fPIC "$BASE/locationwidth/walk.cpp" -o "$SO"
python3 testtrack.py
if test -f SHA256SUMS; then shasum -a 256 -c SHA256SUMS; fi
python3 inspect_tracks.py
