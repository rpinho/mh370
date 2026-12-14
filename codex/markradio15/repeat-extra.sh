set -eu
export PATH="$PWD/../../env/bin:$PATH"
shasum -a 256 -c INPUTS.sha256 >/dev/null
python -B verify_delta.py >delta.log
python -B difference.py
python -B pullout.py >pullout.log
shasum -a 256 -c EXTRA.sha256
git diff --exit-code
