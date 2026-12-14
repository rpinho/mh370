set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 axes.py
python3 fit.py
python3 judge.py
shasum -a 256 -c SHA256SUMS
