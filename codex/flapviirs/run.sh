set -eu
export PYTHONDONTWRITEBYTECODE=1 PATH="../../env/bin:$PATH"
python rank.py >rank.txt
python verify.py >verify.txt
python timing.py >timing.txt
python condition.py >condition.txt
