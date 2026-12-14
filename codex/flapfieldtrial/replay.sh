#!/bin/sh
set -eu
py=${PYTHON:-../env/bin/python}
for script in keys figs estimates contrast controls overlays
do
  "$py" -B "$script.py"
done
git diff --exit-code -- '*.csv'
