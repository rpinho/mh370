set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c RAW.SHA
python control.py &
a=$!
python check.py &
b=$!
python vectors.py
wait "$a"
wait "$b"
shasum -a 256 -c RESULTS.SHA
