#!/bin/sh
set -eu
mkdir -p .replay
target=$(mktemp -d "$PWD/.replay/test.XXXXXX")
git clone --no-local -q . "$target/markvessel15/src"
for name in markshipdays markfullscan
do ln -s "$(cd ../../"$name" && pwd)" "$target/$name"
done
cd "$target/markvessel15/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
