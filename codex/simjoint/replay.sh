set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B joint.py |diff - result.txt
shasum -a 256 -c SHA256SUMS
