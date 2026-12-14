set -eu
. ./init.sh "$@"
python3 edge.py
python3 turn.py
shasum -a 256 -c STRESS_SHA256SUMS
