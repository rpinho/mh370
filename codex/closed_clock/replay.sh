#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 preflight.py > gates.txt
python3 evaluate.py
python3 confirm.py
shasum -a 256 -c SHA256SUMS
