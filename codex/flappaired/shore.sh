set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c shore.sha256
../../flaphold/env/bin/python -B crossarc.py
sh run.sh shorerun.py
sh run.sh shorescore.py
git diff --exit-code --stat
