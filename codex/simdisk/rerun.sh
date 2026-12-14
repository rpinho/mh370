set -eu
export MPLCONFIGDIR="$(cd .. && pwd)/mpl"
python -B fields.py >fields.txt
python -B tests.py >tests.txt
python -B shapes.py >shapes.txt
python -B bound.py >bound.txt
python -B clocktest.py >clocktest.txt
python -B early.py >early.txt
python -B perturb.py >perturb.txt
