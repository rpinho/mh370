set -eu
python -B fields.py >fields.txt
python -B tests.py >tests.txt
python -B geo.py >geo.txt
python -B masks.py >masks.txt
python -B refine.py >refine.txt
python -B tight.py >tight.txt
python -B visual.py >visual.txt
python -B overlay.py >overlay.txt
python -B project.py >project.txt &
intjob=$!
python -B band.py >band.txt &
bandjob=$!
python -B exception.py >exception.txt
python -B positive.py >positive.txt
python -B challenge.py >challenge.txt
wait "$intjob"
wait "$bandjob"
python -B checkfit.py >checkfit.txt
python -B disk.py >disk.txt
python -B native.py >native.txt
python -B perimeter.py >perimeter.txt
