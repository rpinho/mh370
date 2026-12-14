set -eu
shasum -a 256 -c INPUTS
../../env/bin/python -B check.py >run.log
../../env/bin/python -B verify.py >validate.log
shasum -a 256 -c OUTPUTS
