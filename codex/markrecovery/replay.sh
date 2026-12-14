set -eu
shasum -a 256 -c INPUTS.sha256
../../flaphold/env/bin/python -B audit.py > run.log
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
