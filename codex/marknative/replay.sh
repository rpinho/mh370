set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c inputs.sha256 > /dev/null
py=../../surveygap/env/bin/python
"$py" cells.py > native.txt
"$py" geometry.py
"$py" historical.py > historical.txt
