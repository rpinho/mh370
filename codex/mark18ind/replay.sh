set -eu
. ./env.sh
mkdir -p tmp
dir=$(mktemp -d "$PWD/tmp/check.XXXXXXXX")
git clone --quiet --no-local . "$dir"
ln -s "$PWD/raw" "$dir/raw"
cd "$dir"
git rev-parse --short HEAD
sh run.sh
test -z "$(git status --porcelain)"
