#!/bin/sh
set -eu
cd "$(dirname "$0")"
for script in signals.py modified.py bounds.py examples.py controls.py sensitivity.py validate.py scan.py; do
  echo "Running $script"
  "${PYTHON:-python3}" -B "$script"
done
