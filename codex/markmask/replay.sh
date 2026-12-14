set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
for k in track stats matches route analytic compare stress controls
do
 python "$k.py" >"$k.txt"
done
shasum -a 256 -c SHA256SUMS
