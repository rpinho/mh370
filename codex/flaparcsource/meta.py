from get import requests_
from links import u
import json,hashlib
from pathlib import Path
urls={**requests_,**u,
'operational.pdf':'https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf',
'search.json':'https://www.arcgis.com/sharing/rest/search?q=%28title%3A%227th%22+OR+title%3A%22seventh%22+OR+title%3A%22MH370%22%29+AND+orgid%3AwfNKYeHsOyaFyPw3&f=json&num=100',
'fact.pdf':'https://www.atsb.gov.au/sites/default/files/media/5187038/mh370_burst_timing_offset_dec2014.pdf'}
out={p.name:dict(source=urls[p.name],digest=hashlib.sha256(p.read_bytes()).hexdigest())for p in sorted(Path('raw').glob('*'))}
Path('sources.json').write_text(json.dumps(out,indent=1)+'\n')
