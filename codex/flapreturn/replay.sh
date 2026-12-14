set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c RAW.SHA
python - <<'PY'
from study import *
tests()
meta,pos=parse()
pts=np.vstack([pos[:,1:],np.array([[r['end_lon'],r['end_lat']]for r in meta])])
save('registered_events',eventrows(meta,pos,distances(pts,'gshhg_high.zip')))
PY
shasum -a 256 -c RAW.SHA
python forecast.py
python score.py &
a=$!
python sensitivity.py &
b=$!
python once.py
python bounds.py
wait "$a"
wait "$b"
shasum -a 256 -c RESULTS.SHA
