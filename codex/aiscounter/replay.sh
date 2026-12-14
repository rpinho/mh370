set -eu
shasum -a 256 -c SHA256SUMS
sh batch.sh
shasum -a 256 -c SHA256SUMS
