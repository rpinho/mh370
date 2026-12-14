#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" prearc.py
"$PY" trajectory.py
shasum -a 256 -c checksums.sha256
