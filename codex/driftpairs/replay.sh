set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
python tests.py >tests.txt
python run.py >run.txt
python score.py
python actual.py >actual.txt
python lag.py
python boundary.py
python check.py >check.txt
shasum -a 256 -c SHA256SUMS
