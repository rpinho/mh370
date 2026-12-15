set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 test.py
python3 integrate.py
shasum -a 256 -c results.sha256
