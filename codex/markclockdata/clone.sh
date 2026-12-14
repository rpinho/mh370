#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/markclockdata/src"
awk '{print $2}' INPUTS | while read -r file
do
 abs="$dst/markclockdata/src/$file"
 mkdir -p "$(dirname "$abs")"
 ln -s "$PWD/$file" "$abs"
done
cd "$dst/markclockdata/src"
sh run.sh
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
