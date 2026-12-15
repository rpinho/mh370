set -eu
export PYTHONDONTWRITEBYTECODE=1
export BASE="${1:-..}"
export SO="$(mktemp -d)/walk.so"
trap 'rm -f "$SO"; rmdir "$(dirname "$SO")"' EXIT
c++ -std=c++17 -O3 -shared -fPIC walk.cpp -o "$SO"
python3 width.py
python3 check.py
shasum -a 256 -c SHA256SUMS
