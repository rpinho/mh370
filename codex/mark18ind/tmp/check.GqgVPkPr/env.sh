export PYTHONDONTWRITEBYTECODE=1
P=${P:-$(cd ../../markoperator/src/.reg/bin && pwd)/python}
B=${B:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
export P B
