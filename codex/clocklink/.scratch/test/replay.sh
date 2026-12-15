set -eu
python3 -B run.py
(python3 -B report.py && python3 -B validate.py && python3 -B boundary.py && python3 -B doppler.py) | diff - results.txt
shasum -a 256 -c SHA256SUMS
