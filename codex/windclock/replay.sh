#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 preflight.py > gates.txt
python3 combine.py
python3 verify.py
shasum -a 256 -c SHA256SUMS
