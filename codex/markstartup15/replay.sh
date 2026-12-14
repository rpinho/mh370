#!/bin/sh
set -eu
cd "$(dirname "$0")"
python=${PYTHON:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
if [ ! -x "$python" ]; then python=python3; fi
shasum -a 256 -c SHA256SUMS
"$python" -I check.py >audit.txt
shasum -a 256 -c RESULTS.sha256
cat audit.txt
