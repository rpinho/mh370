#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
"$py" test.py
"$py" verify.py
"$py" score.py
"$py" rk4.py

shasum -a 256 -c inputs.sha256 >/dev/null
