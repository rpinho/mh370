set -eu
export PATH="$PWD/../../env/bin:$PATH"
shasum -a 256 -c INPUTS.sha256 >/dev/null
sh checks.sh >controls.log
python -B radio.py >bounds.log &
p=$!
python -B direct.py >direct.log
python -B extent.py >extent.log
python -B tighten.py >tighten.log
wait "$p"
shasum -a 256 -c RESULTS.sha256
git diff --exit-code
