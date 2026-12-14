set -eu
shasum -a256 -c INPUTS
../../env/bin/python -B trade.py >run.log
../../env/bin/python -B tight.py
shasum -a256 -c OUTPUTS
