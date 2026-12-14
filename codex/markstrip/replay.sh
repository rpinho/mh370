set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 strips.py > screen.txt
python3 arcs.py
python3 referee.py > referee.txt
shasum -a 256 -c SHA256SUMS
