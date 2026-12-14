set -eu
. ./init.sh "$@"
python3 screen.py
python3 audit.py
python3 narrow.py
shasum -a 256 -c SHA256SUMS
