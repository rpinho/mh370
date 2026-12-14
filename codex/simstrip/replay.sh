set -eu
shasum -a 256 -c SHA256SUMS
python -B texture.py >texture.txt
python -B independent.py >independent.txt
python -B confirm.py >confirm.txt
python -B check.py >check.txt
shasum -a 256 -c SHA256SUMS
