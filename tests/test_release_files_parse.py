"""Every released .py, .json and .geojson file must parse.

The 2026-12-14 initial release shipped 48 files that did not parse: the privacy
scrubber cut string literals off at the embargo text. This test keeps that from
coming back. Run with `pytest tests/` or `python tests/test_release_files_parse.py`.
"""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv"}


def release_files():
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and p.suffix in {".py", ".json", ".geojson"} and not SKIP_DIRS & set(p.parts):
            yield p


def parse_errors():
    errors = []
    for p in release_files():
        text = p.read_text(encoding="utf-8")
        try:
            if p.suffix == ".py":
                ast.parse(text, filename=str(p))
            else:
                json.loads(text)
        except (SyntaxError, ValueError) as exc:
            errors.append(f"{p.relative_to(ROOT)}: {exc}")
    return errors


def test_release_files_found():
    assert sum(1 for _ in release_files()) > 100


def test_release_files_parse():
    errors = parse_errors()
    assert not errors, "\n".join(errors)


if __name__ == "__main__":
    errs = parse_errors()
    n = sum(1 for _ in release_files())
    print(f"{n} files checked, {len(errs)} failed")
    for e in errs:
        print(e)
    raise SystemExit(1 if errs else 0)
