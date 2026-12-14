set -eu
P=../../flaphold/env/bin/python
"$P" -Bu westtracks.py
"$P" -Bu coast.py
"$P" -Bu factor.py
"$P" -Bu effects.py
"$P" -Bu air.py
git diff --exit-code --stat
