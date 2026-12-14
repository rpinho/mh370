#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS
python3 -B audit.py >result.txt
shasum -a 256 -c SHA256SUMS
