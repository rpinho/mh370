set -eu
git ls-files |grep -v '^SHA256SUMS$'|LC_ALL=C sort|while read -r f;do shasum -a 256 "$f";done >SHA256SUMS
shasum -a 256 ../../flapcoastgeo/raw/gsh.zip ../../flapcoastgeo/src/coast.h ../../flapcoastgeo/src/shore.h ../../flapcoastgeo/src/shore.bin ../../flapcoastgeo/src/source.py >>SHA256SUMS
