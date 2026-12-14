set -eu
python -B fields.py
python -B -c 'import project,refine;project.test();refine.test()'
python -B tests.py
