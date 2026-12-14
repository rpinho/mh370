set -eu
shasum -a 256 -c INPUTS.sha256 >/dev/null
(cd ../../markstriptest/src && shasum -a 256 -c INPUTS.sha256 >/dev/null)
p=../../flaphold/env/bin/python
"$p" -Bu go.py >../last-run.log
"$p" -B audit.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
