set -eu
shasum -a 256 -c INPUTS.sha256
../../env/bin/python -Bu test.py
shasum -a 256 -c RESULTS.sha256
git diff --exit-code
