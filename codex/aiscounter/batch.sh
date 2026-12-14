set -eu
python3 -B area.py >area.txt
python3 -B count.py >count.txt &
p=$!
python3 -B scan.py 0 >scan.txt
wait "$p"
python3 -B scan.py -5 >minus.txt &
p=$!
python3 -B scan.py 5 >plus.txt &
q=$!
python3 -B example.py >example.txt
wait "$p"
wait "$q"
python3 -B adversary.py >adversary.txt &
p=$!
python3 -B referee.py >referee.txt
wait "$p"
