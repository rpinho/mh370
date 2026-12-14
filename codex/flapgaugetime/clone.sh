#!/bin/sh
set -eu
export ROOT="$(realpath ../..)" PATH="$(realpath ../../env/bin):$PATH"
git clone -q --no-local . "$1"
cd "$1"
sh replay.sh
git status --short
