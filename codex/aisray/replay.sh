set -eu
export PYTHONDONTWRITEBYTECODE=1
python rays.py > rays.txt
python independent.py > independent.txt
python placebo.py > placebo.txt
shasum -a 256 -c SHA256SUMS
