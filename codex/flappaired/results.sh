set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -c reg.sha256
sh run.sh official.py
sh run.sh calibration.py
sh run.sh evidence.py
git diff --exit-code --stat
