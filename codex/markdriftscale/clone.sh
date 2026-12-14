#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/markdriftscale/src"
awk '{print $2}' INPUTS | while read -r file
do
 abs="$dst/markdriftscale/src/$file"
 mkdir -p "$(dirname "$abs")"
 ln -s "$PWD/$file" "$abs"
done
cd "$dst/markdriftscale/src"
sh run.sh
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
