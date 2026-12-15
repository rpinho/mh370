#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python reduce.py
python verify.py
shasum -a 256 -c SHA256SUMS > /dev/null
echo "Verified $(wc -l < SHA256SUMS) hashes"
