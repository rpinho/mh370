#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
"${PYTHON:-python3}" area.py
if [ "$#" -eq 1 ]; then
 "${PYTHON:-python3}" assemble.py "$1"
 "${PYTHON:-python3}" residual.py
fi

shasum -a 256 -c inputs.sha256 >/dev/null
