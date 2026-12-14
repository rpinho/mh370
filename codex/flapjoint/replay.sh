#!/bin/sh
set -eu
P=../../env/bin/python
"$P" -B panel.py > run.log
"$P" -B checks.py >> run.log
"$P" -B extension.py >> run.log
git diff --exit-code --stat
