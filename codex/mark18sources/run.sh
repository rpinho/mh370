#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
p=${PYTHON:-python3}
"$p" -B compare.py >geometry.log
"$p" -B lineage.py >lineage.log
"$p" -B charts.py >charts.log
"$p" -B operator_test.py >operator.log
"$p" -B nearby.py
"$p" -B controls.py >controls.log
shasum -a 256 -c OUTPUTS.sha256
