set -eu
shasum -a 256 -c sources.sha256 > /dev/null
PYTHONDONTWRITEBYTECODE=1 ../../flaphold/env/bin/python map.py > result.txt
