set -eu
P=../../flaphold/env/bin/python
shasum -a 256 -c dense.sha256
shasum -a 256 -c ../../flappaired/src/segment.sha256
shasum -a 256 -c experiment.sha256
"$P" -B experiment.py
"$P" -Bu vector.py
git diff --exit-code --stat
