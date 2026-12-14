#!/bin/sh
set -eu
export ENV="${ENV:-$PWD/.reg}"
mkdir -p .replay
testdir=$(mktemp -d "$PWD/.replay/verify.XXXXXX")
mkdir -p "$testdir/work/markoperator"
git clone -q --no-local . "$testdir/work/markoperator/src"
for name in marknav markleverage markshipdays marknewcoverage markgrid markinfill
do
    ln -s "$(cd ../../"$name" && pwd)" "$testdir/work/$name"
done
cd "$testdir/work/markoperator/src"
sh run.sh
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code
test -z "$(git status --porcelain)"
printf 'clean replay %s\n' "$(git rev-parse HEAD)"
