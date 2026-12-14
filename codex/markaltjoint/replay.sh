set -eu
shasum -a 256 -c INPUTS
../../env/bin/python -B test.py >run.log
../../env/bin/python -B validate.py >check.log
shasum -a 256 -c OUTPUTS
