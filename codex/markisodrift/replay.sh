set -eu
shasum -a 256 -c INPUTS.sha256 >/dev/null
(cd ../../markstriptest/src && shasum -a 256 -c INPUTS.sha256 >/dev/null)
p=../../flaphold/env/bin/python
"$p" -Bu paths.py >../run.log
"$p" -B score_sst.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
