set -eu
shasum -a 256 -c dense.sha256
shasum -a 256 -c ../../flappaired/src/segment.sha256
../../flaphold/env/bin/python -Bu touch.py
git diff --exit-code --stat
