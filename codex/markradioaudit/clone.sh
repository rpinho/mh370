#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/markradioaudit/src"
ln -s "$(cd ../../markradio15 && pwd)" "$dst/markradio15"
cd "$dst/markradioaudit/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
