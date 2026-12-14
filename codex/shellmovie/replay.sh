set -eu
shasum -a 256 -c INPUTS.sha256
../../flapcarbon/env/bin/python -B reduce.py
../../flaphold/env/bin/python -B check_movie.py
shasum -a 256 -c OUTPUTS.sha256
git diff --exit-code --stat
