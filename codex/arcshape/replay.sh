#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 controls.py
python3 gates.py
python3 search.py
c++ -std=c++17 -O3 -shared -fPIC fast.cpp -o ../fast.so
python3 multi.py
python3 refine.py
python3 corrections.py
python3 independent.py
python3 comparison.py
