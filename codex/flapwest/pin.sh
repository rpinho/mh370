set -eu
git ls-files | grep -v '^SHA256SUMS$' | LC_ALL=C sort | while read -r f;do shasum -a 256 "$f";done >SHA256SUMS
shasum -a 256 ../raw/gsh2 ../raw/gsh2.json ../raw/part1e.pdf ../raw/part1e.pdf.json ../raw/original2.pdf >>SHA256SUMS
