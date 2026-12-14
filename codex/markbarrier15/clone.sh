#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/markbarrier15/src"
for d in marklines15 markfullscan surveygap
do ln -s "$(cd ../../"$d" && pwd)" "$dst/$d"
done
cd "$dst/markbarrier15/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
