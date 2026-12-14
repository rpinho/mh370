set -eu
py=../env/bin/python
"$py" -B validate.py
"$py" -B challenge.py &
pid=$!
"$py" -B generate.py
wait "$pid"
"$py" -B referee.py
git diff --exit-code -- arc.csv sensitivity.csv
