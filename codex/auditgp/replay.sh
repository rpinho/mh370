#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
"${PYTHON:-python3}" check.py

shasum -a 256 -c inputs.sha256 >/dev/null
