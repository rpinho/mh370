set -eu
P=../../flaphold/env/bin/python
shasum -a 256 -c CHECKSUMS
"$P" -Bu transfer.py 17 1 1
"$P" -Bu transfer.py 17 4 1
"$P" -Bu transfer.py 17 1 3
"$P" -B score.py
"$P" -Bu november.py
"$P" -B novembercheck.py
../../env/bin/python -Bu shorecheck.py
"$P" -B cross.py
"$P" -B air.py
git diff --exit-code --stat
