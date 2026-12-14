#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS
PY=${PY:-<local>
"$PY" audit.py | diff -u expected.txt -
