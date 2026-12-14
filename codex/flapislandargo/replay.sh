#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
py=../../argopath/.venv/bin/python
shasum -a 256 -c indices.sha256
"$py" index.py
"$py" run.py
"$py" episodes.py
"$py" validate.py
git diff --exit-code
