set -eu
shasum -a256 -c INPUTS
../../env/bin/python -B transport.py >run.log
shasum -a256 -c OUTPUTS
