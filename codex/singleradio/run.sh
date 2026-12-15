set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B check.py > result.txt
python3 -B match.py > matched.txt
python3 -B braking.py > brake.txt
python3 -B compare.py > compared.txt
for file in states.csv braking.csv tests.csv; do cmp "$file" "../singlefuel/$file"; done
shasum -a 256 -c SHA256SUMS
