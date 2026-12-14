set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
if test "${1:-}" = full; then
 shasum -a 256 -c RAW
 python align.py >alignment.txt
 python orient.py >orient.txt
 python pair.py >pair.txt
 python chips.py >chips.txt
fi
for f in checks regression compare transfer independent; do
 python "$f.py" >"$f.txt"
done
python verify.py
shasum -a 256 -c SHA256SUMS
