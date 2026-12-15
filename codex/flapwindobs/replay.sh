set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH"
shasum -a 256 -c SHA256SUMS
python sources.py
python wind.py
python audit.py &
pid=$!
python cross.py
python domain.py
python masks.py
wait "$pid"
shasum -a 256 -c SHA256SUMS
