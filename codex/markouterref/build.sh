#!/bin/sh
set -eu
mkdir -p tmp
clang++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC tile.cpp -o tmp/tile.so
