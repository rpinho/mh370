#!/bin/sh
set -eu
shasum -c source.sha256
python instrument.py
python baseline.py &
ref=$!
python paired.py
python crossed.py
python calm.py
wait "$ref"
python audit.py > results.txt
git diff --exit-code -- results.txt '*.csv' reference.json src/tracked.py
