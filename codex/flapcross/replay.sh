set -eu
shasum -a 256 -c INPUTS.sha256 > /dev/null
../../env/bin/python -Bu collect.py
for p in fit transfer shifted;do ../../flaphold/env/bin/python -Bu "$p.py";done
shasum -a 256 -c OUTPUTS.sha256
git diff --stat --exit-code
