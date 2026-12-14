set -eu
shasum -a 256 -c SHA256SUMS
python -B route.py >run.txt
for k in bound tight witness stop regression boundary;do python -B "$k.py" >"$k.txt";done
shasum -a 256 -c SHA256SUMS
