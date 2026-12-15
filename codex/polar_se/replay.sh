set -eu
export OPENBLAS_NUM_THREADS=1
export POLAR_LIB_DIR="$(mktemp -d)"
trap 'rm -f "$POLAR_LIB_DIR/rapid.so" && rmdir "$POLAR_LIB_DIR"' EXIT
c++ -std=c++17 -O3 -shared -fPIC rapid.cpp -o "$POLAR_LIB_DIR/rapid.so"
python3 -Bu fit.py
python3 -Bu extend.py
python3 -Bu evaluate.py
python3 -Bu sweep.py
python3 -B regress.py
