#!/bin/sh
set -eu
shasum -a 256 -c INPUTS.sha256
for f in controls evaluate adjacent
do
    "${PYTHON:-python3}" -B "$f.py"
done > results.txt
cat results.txt
