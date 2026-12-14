set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c segment.sha256
sh run.sh segment.py
sh run.sh segment_score.py
git diff --exit-code --stat
