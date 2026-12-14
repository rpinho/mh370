set -eu
P=../../flaphold/env/bin/python
shasum -a 256 -c INPUTS.sha256
"$P" -Bu wet.py
"$P" -Bu forecast.py
"$P" -Bu historical.py
"$P" -Bu stress.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
