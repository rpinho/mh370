set -eu
shasum -a 256 -c INPUTS
../../env/bin/python -B bound.py >run.log
shasum -a 256 -c OUTPUTS
