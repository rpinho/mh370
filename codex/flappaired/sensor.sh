set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -c sat.sha256
sh run.sh sensor.py
sh run.sh score_sensor.py
git diff --exit-code --stat
