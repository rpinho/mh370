#!/bin/sh
set -eu
mkdir -p .replay
where=$(mktemp -d "$PWD/.replay/test.XXXXXX")
git clone --no-local -q . "$where/markshape15/src"
for d in markfullscan surveygap turncomplete markrepeat
do ln -s "$(cd ../../"$d" && pwd)" "$where/$d"
done
cd "$where/markshape15/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
