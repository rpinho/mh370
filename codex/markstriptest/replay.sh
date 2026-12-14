set -eu
shasum -a 256 -c INPUTS.sha256
p=../../surveygap/env/bin/python
"$p" -B foot.py >area.log
"$p" -B rebuild.py >rebuild.log
"$p" -B score.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
