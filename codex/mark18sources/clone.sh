#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/mark18sources/src"
awk '{print $2}' INPUTS.sha256 | while read file
do
 abs="$dst/mark18sources/src/$file"
 mkdir -p "$(dirname "$abs")"
 ln -s "$PWD/$file" "$abs"
done
cd "$dst/mark18sources/src"
sh run.sh
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
