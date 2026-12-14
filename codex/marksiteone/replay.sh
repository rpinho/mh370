#!/bin/sh
set -eu
shasum -a 256 -c checksums.txt
python audit.py | diff -u audit.txt -
python controls.py | diff -u controls.txt -
