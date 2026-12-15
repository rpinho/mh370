#!/bin/sh
set -eu
export MPLCONFIGDIR="$PWD/mpl"
export PYTHONDONTWRITEBYTECODE=1
python compare.py > comparison.log
python sensitivity.py > sensitivity.log
python buoys.py > buoy.log
python drogue.py > droguetest.log
python validate.py > validate.log
python chart.py > chart.log
cat validate.log
