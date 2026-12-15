set -eu
export PATH="../../env/bin:$PATH" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python calc.py > calc.txt
python control.py > control.txt
