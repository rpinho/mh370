set -eu
shasum -a 256 -c INPUTS
../../markoperator/src/.reg/bin/python -B join.py >run.log
shasum -a 256 -c OUTPUTS
