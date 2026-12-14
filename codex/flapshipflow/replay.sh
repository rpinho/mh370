set -eu
shasum -a 256 -c INPUTS.sha256 >/dev/null
../../env/bin/python -B bins.py
for file in test common shear matched; do ../../flaphold/env/bin/python -Bu "$file.py"; done
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
