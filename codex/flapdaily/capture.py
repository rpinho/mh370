"""Interpret locally captured Internet Archive availability results, without contacting the network."""
import json
from pathlib import Path
def url(k):
 v=json.loads(Path('raw/'+k+'.json').read_text())['archived_snapshots']['closest']
 return v['url'].replace('http://web.archive.org','https://web.archive.org').replace(v['timestamp']+'/',v['timestamp']+'id_/')
