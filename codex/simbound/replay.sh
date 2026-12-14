#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
python3 controls.py
python3 bounds.py
python3 smooth.py
python3 hidden.py
python3 level.py
python3 jerk.py
shasum -a 256 -c SHA256SUMS
