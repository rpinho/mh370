set -eu
. ./init.sh "$@"
python3 seed.py
python3 propagate.py
python3 overlay.py
python3 spatial.py
python3 fast.py
python3 compare.py
shasum -a 256 -c SHA256SUMS
