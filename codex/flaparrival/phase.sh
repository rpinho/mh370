set -eu
P=../../flaphold/env/bin/python
shasum -c WINDOW.sha256
"$P" -Bu maptime.py
"$P" -Bu phase.py
git diff --exit-code --stat
