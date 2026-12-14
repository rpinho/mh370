set -eu
shasum -a 256 -c SHA256SUMS
python audit.py
python chart.py
