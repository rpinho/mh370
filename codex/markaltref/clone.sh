#!/bin/sh
set -eu
mkdir -p .replay
dst=$(mktemp -d "$PWD/.replay/clone.XXXXXX")
git clone --no-local -q . "$dst/markaltref/src"
awk '{print $2}' INPUTS | while read -r file
do
 abs="$dst/markaltref/src/$file"
 mkdir -p "$(dirname "$abs")"
 ln -s "$PWD/$file" "$abs"
done
cd "$dst/markaltref/src"
sh run.sh
git diff --exit-code
test -z "$(git status --porcelain)"
git rev-parse HEAD
