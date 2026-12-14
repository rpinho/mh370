set -eu
shasum -a 256 -c INPUTS.sha256
../../env/bin/python -B bound.py >controls.log
../../env/bin/python -B run.py >study.log
../../env/bin/python -B sensitive.py >injection.log
shasum -a 256 -c RESULTS.sha256
