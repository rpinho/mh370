#!/bin/sh
set -eu
python3 -B area.py
python3 -B register.py
python3 -B regress.py
python3 -B records.py
shasum -a 256 -c SHA256SUMS
