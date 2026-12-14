#!/bin/sh
set -eu
export LC_ALL=C
uv venv --allow-existing --python 3.14 .venv >&2
uv pip install --link-mode=copy -r requirements.in >&2
.venv/bin/python audit.py --real
.venv/bin/python stress.py
