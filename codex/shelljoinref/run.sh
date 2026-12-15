#!/bin/sh
set -eu
export USF="$(cd "$1" && pwd)"
cd "$(dirname "$0")"
c++ -std=c++17 -O3 parse.cpp -o parse
c++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared dtw.cpp -o dtw.so
trap 'unlink dump.bin' EXIT
./parse < "$USF/feb_all.csv" > dump.bin
python audit.py
