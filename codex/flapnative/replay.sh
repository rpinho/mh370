set -eu
export PYTHONDONTWRITEBYTECODE=1
export FIELD_TABLE=first.csv
python3 native.py ../validated 2
python3 compare.py 2
python3 sensitivity.py 2
python3 disks.py ../validated
shasum -a 256 -c EARLY.sha256
