#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
p=../../flaphold/env/bin/python
shasum -a 256 -c INPUTS.sha256 >/dev/null
"$p" -B tests.py > tests.log
"$p" -B leverage.py > leverage.log
"${CHART_ENV:-.chart}/bin/python" -B chart.py > chart.log
