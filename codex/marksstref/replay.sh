#!/bin/sh
set -eu
shasum -a 256 -c inputs.sha256
python audit.py
python argo.py
python tracks.py
python -m unittest -v
git diff --exit-code -- result.json controls.json drifters.json argocheck.json
