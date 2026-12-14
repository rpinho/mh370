set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 lab.py
python3 measure.py &
a=$!
python3 resolve.py &
b=$!
python3 opposite.py
python3 attack.py
python3 headings.py
wait "$a"
wait "$b"
python3 summary.py
python3 check.py
shasum -a 256 -c SHA256SUMS
