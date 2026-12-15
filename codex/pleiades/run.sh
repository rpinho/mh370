#!/bin/sh
set -eu
export MPLCONFIGDIR="$PWD/mpl"
if test -f GA.pdf; then python verify.py; fi
python build.py
python frames.py
python checks.py
python plot.py
