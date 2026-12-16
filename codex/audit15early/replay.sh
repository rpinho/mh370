#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1
for script in audit geometry envelope limits lens verify; do
 "${PYTHON:-python3}" "$script.py"
done

shasum -a 256 -c inputs.sha256 >/dev/null
