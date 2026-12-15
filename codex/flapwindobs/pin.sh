set -eu
git ls-files |grep -v '^SHA256SUMS$'|LC_ALL=C sort|while read -r f;do shasum -a 256 "$f";done > SHA256SUMS
cut -f1 sources.tsv | xargs shasum -a 256 >> SHA256SUMS
