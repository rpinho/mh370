set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 audit.py > checks.txt
python3 witness.py >> checks.txt
python3 zero.py >> checks.txt
python3 referee.py >> checks.txt
shasum -a 256 -c SHA256SUMS
