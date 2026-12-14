set -eu
export PATH="$PWD/../../env/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PROJ_NETWORK=OFF
unset PYTHONOPTIMIZE
shasum -a 256 -c INPUTS
for f in primary_enclosed_refined.csv dhj0valid_enclosed_refined.csv primary_enclosed.csv; do cmp "$f" "../../markwide/src/$f"; done
cmp gp.csv ../../markfullscan/src/primary_refined.csv
sh checks.sh >controls.log
python -B screenwide.py
python -B whole.py
shasum -a 256 -c OUTPUTS
git diff --exit-code
test -z "$(git status --porcelain)"
