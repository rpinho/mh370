set -eu
git ls-files |grep -v '^SHA256SUMS$'|LC_ALL=C sort|while read -r f;do shasum -a 256 "$f";done > SHA256SUMS
shasum -a 256 ../../flapwest/raw/part1e.pdf >> SHA256SUMS
