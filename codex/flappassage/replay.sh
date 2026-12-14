set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c RAW.SHA
python study.py
python checks.py &
child=$!
python independent.py
wait "$child"
shasum -a 256 -c PRODUCTS.SHA
