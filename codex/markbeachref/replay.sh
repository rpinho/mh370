#!/bin/sh
set -eu
cd "$(dirname "$0")"
py="${PYTHON:-<local>/agy_swarm_1213/mh370_drift_bayesian/.venv/bin/python}"
if [ "${1:-}" = full ]; then "$py" extract.py; fi
"$py" audit.py
"$py" check.py
git diff --exit-code -- '*.csv' '*.json'
