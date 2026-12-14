#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS
python3 -B evaluate.py >results.txt
shasum -a 256 -c SHA256SUMS
