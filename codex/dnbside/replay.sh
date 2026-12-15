#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
if [ "$#" -gt 0 ]; then
    python3 -B catalog.py "$1"
    shasum -a 256 -c SHA256SUMS
fi
if [ "$#" -gt 1 ]; then
    python3 -B grab.py "$2"
    shasum -a 256 -c SHA256SUMS
fi
python3 -B test.py
python3 -B degrade.py
python3 -B report.py
python3 -B bias.py
shasum -a 256 -c SHA256SUMS
