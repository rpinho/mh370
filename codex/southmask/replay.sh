#!/bin/sh
set -eu
export MH_ROOT="$(cd "${1:-..}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
here=$PWD
(cd "$MH_ROOT";shasum -a 256 -c "$here"/siblings.txt)
for job in survey check edges motion;do python3 "$job.py";done
shasum -a 256 -c SHA256SUMS
