set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH" PYTHONPATH=../local
shasum -a 256 -c SHA256SUMS
python native.py &
p=$!
python grib.py
PYTHONPATH=../codec python official.py
python axis.py
python edges.py
wait "$p"
python compare.py &
p=$!
python physical.py
wait "$p"
python span.py &
pid=$!
PYTHONPATH=../codec python allcodes.py
python calendars.py
wait "$pid"
PYTHONPATH=../codec python codevals.py
python exceptions.py
shasum -a 256 -c SHA256SUMS
