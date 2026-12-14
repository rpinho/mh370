#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
../../env/bin/python maps.py >fit.txt
git diff --exit-code
test -z "$(git status --porcelain)"
