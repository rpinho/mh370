set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B probe.py | diff - result.txt
python3 -B referee.py | diff - independent.txt
if [ "$#" -gt 0 ]; then python3 -B referee.py "$1" | diff - full.txt; fi
shasum -a 256 -c SHA256SUMS
