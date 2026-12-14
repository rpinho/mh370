#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/marklineblind15/src"
for d in markgeo15 surveygap
do ln -s "$(cd ../../"$d" && pwd)" "$dst/$d"
done
cd "$dst/marklineblind15/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
