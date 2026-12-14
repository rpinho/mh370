set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 mission.py
python3 referee.py > checks.txt
cat checks.txt
shasum -a 256 -c SHA256SUMS
