set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c sources.sha256 >/dev/null
(cd ../../markgrid/src && shasum -a 256 -c INPUTS.sha256 >/dev/null)
../../surveygap/env/bin/python audit.py > audit.txt
../../flaphold/env/bin/python stress.py > stress.txt
