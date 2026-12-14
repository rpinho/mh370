set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH"
shasum -a 256 -c SHA256SUMS
python digit.py &
pid=$!
python spatial.py
wait "$pid"
python compare.py
shasum -a 256 -c SHA256SUMS
