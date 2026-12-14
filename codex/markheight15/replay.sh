set -eu
shasum -a 256 -c INPUTS.sha256
../../env/bin/python -B height.py
../../env/bin/python -B fine.py
shasum -a 256 -c RESULTS.sha256
git diff --exit-code
