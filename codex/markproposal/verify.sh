#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" run.py
"$PY" referee.py
shasum -a 256 -c checksums.sha256
