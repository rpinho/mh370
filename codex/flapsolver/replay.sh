set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c inputs.sha256
python3 run.py
python3 test.py
shasum -a 256 -c results.sha256
