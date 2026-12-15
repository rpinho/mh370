set -eu
. ./setup.sh
python3 -B process.py
python3 -B water.py
python3 -B test.py | diff - results.txt
shasum -a 256 -c SHA256SUMS
