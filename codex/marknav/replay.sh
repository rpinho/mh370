set -eu
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="../vision:${PYTHONPATH:-}"
shasum -a 256 -c SHA256SUMS
python maps.py >maps.txt
python texture.py >texture.txt &
a=$!
python refine.py >refine.txt &
b=$!
python validate.py >validate.txt
python test.py >test.txt
python photo.py >photo.txt
python ledger.py >ledger.txt
python detailed.py >detailed.txt
python reconcile.py >reconcile.txt
python robust.py >robust.txt
wait "$a"
wait "$b"
shasum -a 256 -c SHA256SUMS
