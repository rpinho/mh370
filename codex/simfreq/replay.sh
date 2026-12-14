set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B model.py |diff - main.txt
python3 -B sweep.py |diff - sweep.txt
python3 -B test.py |diff - test.txt
shasum -a 256 -c SHA256SUMS
