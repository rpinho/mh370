#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
p=../../flaphold/env/bin/python
shasum -a 256 -c INPUTS.sha256 >/dev/null
"$p" -B controls.py > validation.txt
"$p" -B project.py >> validation.txt
"$p" -B verify.py >> validation.txt
"$p" -B summary.py > summary.txt
