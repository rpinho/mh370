#!/bin/sh
set -eu
for s in trajectory arc overlap controls challenge spread verify plot; do
  python3 -B "$s.py"
done
