set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 imagery.py
python3 diagnostic.py
python3 referee.py
shasum -a 256 -c IMAGERY.sha256
