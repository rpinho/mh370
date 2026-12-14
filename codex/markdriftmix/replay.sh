set -eu
shasum -a 256 -c INPUTS.sha256 >/dev/null
(cd ../../markstriptest/src && shasum -a 256 -c INPUTS.sha256 >/dev/null)
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 ../../flaphold/env/bin/python -B mix.py
shasum -a 256 -c OUTPUTS.sha256
git diff --stat --exit-code
