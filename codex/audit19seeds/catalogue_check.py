"""Check the upstream literals without importing the upstream module."""
import ast, csv, json, hashlib
from pathlib import Path
src = Path('config.py').read_bytes()
assert hashlib.sha256(src).hexdigest() == json.loads(Path('source_hashes.json').read_text())['config.py']
records, = [n.value.elts for n in ast.parse(src).body if isinstance(n, ast.AnnAssign)
            and getattr(n.target, 'id', None) == '_REAL_DEBRIS_CATALOG']
with open('input.csv', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(records) == len(rows) == 10
for item, row in zip(records, rows):
    assert item.func.id == 'DebrisItem'
    key, region, place, lat, lon, date, days, status, leeway = map(ast.literal_eval, item.args)
    assert [key, region, place, date, days, status, leeway] == [
        row['id'], row['region'], row['place'], row['date'], float(row['days']), row['status'], row['leeway']]
print('All ten records match the upstream catalogue on the seven shared fields.')
