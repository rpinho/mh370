set -eu
export PATH="../../env/bin:$PATH" PYTHONPATH=../local PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python check.py
for script in archive prepare sample score ellipse smos independently verify
do
 python "$script.py" > "$script.txt"
done
