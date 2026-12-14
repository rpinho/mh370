#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS >/dev/null
test_output=$(python check.py "${1:-../../surveygap/raw/gp.zip}")
printf '%s\n' "$test_output" | diff -u result.txt -
cat result.txt
