set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B radio.py
python3 -B check.py
cmp reference.csv rebuilt.csv
python3 -B derivative.py
echo VERIFIED
