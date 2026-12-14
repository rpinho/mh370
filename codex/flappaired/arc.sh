set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
../../flaphold/env/bin/python -Bu geometry.py
sh run.sh arc.py
