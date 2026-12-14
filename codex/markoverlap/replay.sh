set -eu
shasum -a 256 -c inputs.sha256
../../flaphold/env/bin/python -B test.py > run.log
shasum -a 256 -c outputs.sha256
git diff --exit-code --stat
