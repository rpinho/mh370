set -eu
python3 -B test.py >test.txt
python3 -B timing.py >timing.txt
python3 -B tail.py >tail.txt
python3 -B extrapolate.py >extrapolated.txt
python3 -B boundary.py >boundary.txt
python3 -B refine.py >refined.txt
python3 -B join.py >join.txt
python3 -B half.py >half.txt
python3 -B witness.py >witness.txt &
p=$!
python3 -B direction.py >direction.txt &
q=$!
python3 -B optimum.py >optimum.txt
python3 -B sector.py > sector.txt
wait "$q"
wait "$p"
python3 -B adversary.py >adversary.txt
python3 -B geodesic.py >geodesic.txt
python3 -B check.py >check.txt
