#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS
python3 -B survey.py >survey.txt
python3 -B evaluate.py >mbes.txt
python3 -B now.py >now.txt
shasum -a 256 -c SHA256SUMS
