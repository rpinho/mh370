#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
"$py" audit.py
"$py" independent.py
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
