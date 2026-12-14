set -eu
py=../env/bin/python
"$py" -B verify.py
"$py" -B referee.py &
pid=$!
"$py" -B catalog.py
wait "$pid"
"$py" -B referee.py
git diff --exit-code -- registry.csv versions.csv
