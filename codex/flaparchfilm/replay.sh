set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c INPUT.SHA
python verify.py
shasum -a 256 -c OUTPUT.SHA
