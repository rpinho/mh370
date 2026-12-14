set -eu
export PATH="../../env/bin:$PATH" PYTHONPATH=../local PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python read.py
python match.py >summary.txt
python controls.py >controls.txt
python audit.py >audit.txt
python diagnostics.py >diagnostics.txt
