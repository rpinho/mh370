#!/bin/sh
set -eu
mkdir -p tmp
clang++ -std=c++17 -Wall -Wextra -O3 -fPIC -shared runs.cpp -o tmp/runs.so
