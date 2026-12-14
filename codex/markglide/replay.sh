set -eu
shasum -a 256 -c INPUTS.sha256
../../env/bin/python -B test.py |diff - history.txt
../../env/bin/python -B score.py |diff - score.txt
git diff --stat --exit-code
