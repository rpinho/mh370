set -eu
shasum -a 256 -c INPUTS.sha256
p=../../flaphold/env/bin/python
"$p" -B batch.py
for f in grid glide rank rescore broad; do "$p" -B "$f.py"; done
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
