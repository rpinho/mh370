set -eu
shasum -a 256 -c SHA256SUMS
sh rerun.sh
shasum -a 256 -c SHA256SUMS
