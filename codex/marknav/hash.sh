find . -type f ! -name SHA256SUMS ! -path './.git/*' ! -path '*__pycache__*' | sed 's/^\.\///' | LC_ALL=C sort | xargs shasum -a 256 > SHA256SUMS
