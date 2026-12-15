set -eu
p=../../flaphold/env/bin/python
"$p" -B -c 'from tests import controls; controls()'
"$p" -B evaluate.py bran
"$p" -B evaluate.py hycom
"$p" -B compare.py
"$p" -B stress.py
"$p" -B -c 'from tests import accounting; accounting()'
"$p" -B surface.py
shasum -a 256 -c SHA256SUMS
