set -eu
shasum -a 256 -c inputs.sha256
sh run.sh check.py
sh run.sh batch.py
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sh run.sh score.py
git diff --exit-code --stat
