set -eu
cc -std=c11 -O3 -ffp-contract=off -fPIC -shared -Wall -Wextra -Werror coast.c -o coast.so -lm
