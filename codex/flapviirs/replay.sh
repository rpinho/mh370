set -eu
shasum -a 256 -c SHA256SUMS
sh run.sh
shasum -a 256 -c SHA256SUMS
