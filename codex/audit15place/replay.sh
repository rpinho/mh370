#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
"${PYTHON:-python3}" controls.py
"${PYTHON:-python3}" summarize.py > summary.txt
"${PYTHON:-python3}" diagram.py
cat summary.txt

shasum -a 256 -c inputs.sha256 >/dev/null
