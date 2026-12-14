#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 investigate.py
python3 audit.py
shasum -a 256 -c SHA256SUMS
