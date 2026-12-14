set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=../local
export PATH="../../env/bin:$PATH"
shasum -a 256 -c SHA256SUMS
python extract.py
sh build.sh
python verify.py
python measure.py
shasum -a 256 -c SHA256SUMS
