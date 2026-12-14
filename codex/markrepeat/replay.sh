set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GDAL_CACHEMAX=120
unset PYTHONOPTIMIZE
p=../../surveygap/env/bin/python
shasum -a 256 -c INPUTS.sha256 >/dev/null
"$p" -B native.py >native.log
"$p" -B union.py >union.log
"$p" -B two.py >two.log
"$p" -B blind.py >depend.log
"$p" -B test.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
