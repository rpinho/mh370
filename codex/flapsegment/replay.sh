set -eu
shasum -a 256 -c SHA256SUMS
sh build.sh
cc -std=c11 -ffp-contract=off -Wall -Wextra -Werror -O3 coast.c check.c -lm -o ../check
../check &
pid=$!
../../env/bin/python -B verify.py
wait "$pid"
shasum -a 256 -c SHA256SUMS
