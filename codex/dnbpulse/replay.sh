set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
if test "${1:-}" = full;then
 python blackget.py >blackget.txt
 (python cut.py >cut.txt;shasum -a 256 -c RAW) & p1=$!
 (python screen.py >screen.txt;python slotscheck.py;python mode.py >mode.txt;shasum -a 256 -c MODE_RAW) & p2=$!
 (python stages.py >stages.txt;python cal.py;shasum -a 256 -c TEST_RAW) & p3=$!
 wait "$p1"
 wait "$p2"
 wait "$p3"
fi
for k in measure noise power modecheck stagecheck verify black black2 crosscheck;do python "$k.py" >"$k.txt";done
shasum -a 256 -c SHA256SUMS
