set -eu
shasum -a 256 -c INPUTS.sha256
p=../../flaphold/env/bin/python
"$p" -B gen.py >gen.log
"$p" -B regions.py >region.log
shasum -a 256 -c OUTPUTS.sha256
git diff --stat --exit-code
