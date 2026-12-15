set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B check.py |diff - result.txt
python3 -B proof.py |diff - proof.txt
shasum -a 256 -c SHA256SUMS
