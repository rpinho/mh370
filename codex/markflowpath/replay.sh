set -eu
shasum -a 256 -c INPUTS.sha256
p=../../flaphold/env/bin/python
"$p" -B check.py > test.log
"$p" -B run.py > run.log
"$p" -B paired.py > paired.log
"$p" -B cross.py
shasum -a 256 -c OUTPUTS.sha256
git diff --stat --exit-code
