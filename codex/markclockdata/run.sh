#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS
p=${PYTHON:-python3}
q=${PDFPY:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
mkdir -p tmp
"$p" -B controls.py >controls.log
"$q" -I text_check.py
"$p" -B read.py >read.log
"$p" -B analyse.py >analysis.log
"$p" -B contrast.py >contrast.log
"$p" -B audit.py >audit.log
if [ -f OUTPUTS ]; then shasum -a 256 -c OUTPUTS; fi
