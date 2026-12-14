set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c RAW.SHA
python score.py
python verify.py
shasum -a 256 -c PRODUCTS.SHA
