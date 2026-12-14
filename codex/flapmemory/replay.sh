set -eu
P=../../flaphold/env/bin/python
shasum -a 256 -c INPUT.sha256
"$P" -Bu extract.py
"$P" -Bu compare.py
"$P" -Bu mooring.py
shasum -a 256 -c OUTPUT.sha256
git diff --exit-code --stat
