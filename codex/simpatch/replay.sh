set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python test.py >result.txt
python pair.py >joint.txt
python regional.py >regional.txt
python rotate.py >rotate.txt
shasum -a 256 -c SHA256SUMS
