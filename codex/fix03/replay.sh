set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 proximity.py
python3 trend.py
python3 timing.py
shasum -a 256 -c SHA256SUMS
python3 disk.py
grep -q 'timing.csv' SHA256SUMS
python3 -B sensitivity.py |diff - sensitivity.txt
