set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 light.py
python3 sweep.py
python3 check.py
shasum -a 256 -c SHA256SUMS
