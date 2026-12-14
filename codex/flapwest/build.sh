set -eu
cd "$(dirname "$0")"
c++ -std=c++17 -O3 -fPIC -shared tree.cpp -o tree.so
