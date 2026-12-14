set -eu
shasum -a 256 -c INPUTS.sha256
for file in compare stress control; do ../../flaphold/env/bin/python -B "$file.py";done
shasum -a 256 -c OUTPUTS.sha256
git diff --stat --exit-code
