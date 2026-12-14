set -eu
. ./env.sh
shasum -a 256 -c inputs.sha256 > /dev/null
"$P" audit.py controls > controls.log
"$P" audit.py mu & a=$!
"$B" audit.py pdfium & b=$!
"$P" maps.py > maps.log & c=$!
"$P" geo.py > geo.log
"$P" contacts.py > contacts.log
"$P" edge.py > edge.log
wait "$a"
wait "$b"
wait "$c"
"$P" confirm.py > summary.log
if test -f outputs.sha256; then shasum -a 256 -c outputs.sha256; fi
