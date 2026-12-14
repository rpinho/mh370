set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH" PYTHONPATH=../local
git ls-files|grep -v '^SHA256SUMS$'|LC_ALL=C sort|while read -r f;do shasum -a 256 "$f";done >SHA256SUMS
python - <<'PY' | LC_ALL=C sort | xargs shasum -a 256 >> SHA256SUMS
from spanfetch import *
from compare import sat
for k in set(list(span)+key+['problems']):print(raw/k)
for k in sorted(sat.glob('*201405??.gz')):print(k)
print('../../flapnative/src/ocean.npz')
PY
