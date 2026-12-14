set -eu
shasum -a 256 -c INPUTS.sha256
(cd ../../markstriptest/src && shasum -a 256 -c INPUTS.sha256 >/dev/null)
p=../../surveygap/env/bin/python
for v in tile terrain maps;do "$p" -B "$v.py" >"$v.log";done
"$p" -B sensitivity.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
