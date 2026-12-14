set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c RAW.SHA >/dev/null
python count.py
python audit.py
python surface.py
python controls.py
shasum -a 256 -c PRODUCTS.SHA
