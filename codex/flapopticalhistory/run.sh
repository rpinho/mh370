set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH"
python ranking.py
python referee.py > referee.txt
python challenge.py > challenge.txt
python audit.py > audit.txt
python spatial.py >spatial.txt
