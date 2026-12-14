set -eu
shasum -a 256 -c INPUTS
../../markoperator/src/.reg/bin/python -B evaluate.py >run.log
shasum -a 256 -c OUTPUTS
git diff --exit-code
