#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
"${PYTHON:-python3}" -B check.py
shasum -a 256 -c inputs.sha256 >/dev/null
