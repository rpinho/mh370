#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python spectra.py
python referee.py
python subset_check.py
shasum -a 256 -c SHA256SUMS >/dev/null
echo "verified $(wc -l < SHA256SUMS) hashes"
