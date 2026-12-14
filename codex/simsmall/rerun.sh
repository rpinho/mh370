set -eu
export MPLCONFIGDIR="$(cd .. && pwd)/mpl"
python -B fields.py >fields.txt
python -B tests.py >tests.txt
python -B groups.py >groups.txt
python -B edgecheck.py >edgecheck.txt
python -B links.py >links.txt
python -B native.py >native.txt
python -B angular.py >angular.txt
python -B gaps.py >gaps.txt
python -B paired.py >paired.txt
python -B partner.py >partner.txt
python -B gallery.py
python -B witnesses.py >witnesses.txt
python -B sensitivity.py >sensitivity.txt
