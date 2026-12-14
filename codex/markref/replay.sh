set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
python inputs.py >inputs.txt
python reach.py >reach.txt
python sharp.py >sharp.txt
python construction.py >construction.txt
python verify.py >verify.txt
shasum -a 256 -c SHA256SUMS
