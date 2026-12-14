import hashlib,json,requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
base='https://www.dropbox.com/scl/fi/9fgadj8f0yxawn1kjotj1/Ocean-Infinity-Search-Proposal.png?rlkey=q71b4kyqol52e2bmtdpeah3ml&dl=1'
paths={
 'proposal':base,
 'source':'https://www.mh370search.com/2024/05/05/new-search/',
 'release':'https://researchdata.edu.au/the-search-flight-processed-data/4062902',
 'arctitle':'https://www.arcgis.com/sharing/rest/search?f=json&q=MH370%20AND%20(sonar%20OR%20coverage%20OR%20survey%20OR%20tracks)&num=100',
 'aodn':'https://data.gov.au/data/api/3/action/package_show?id=6d94e2ba-6dc6-4726-b72d-09777a04034b',
 'ausdata':'https://data.gov.au/data/api/3/action/package_search?q=GA4426&rows=50',
 'cc':'https://index.commoncrawl.org/CC-MAIN-2023-06-index?url=dapds00.nci.org.au%2Fthredds%2Fcatalog%2Fiy57%2F*&output=json',
 'fugro':'https://www.dutchwatersector.com/news/fugros-equator-takes-aboard-last-underwater-data-on-mh370-search',
 'atsb':'https://www.atsb.gov.au/operational-update',
 'archive':'https://data.gov.au/data/api/3/action/package_search?q=%22MH370%22%20AND%20%22Fugro%22&rows=50',
 'datagov':'https://catalogue.data.govt.nz/api/3/action/package_search?q=MH370',
 'doi':'https://api.crossref.org/works?query.bibliographic=GA4426%20Fugro%20Equator%20MH370%20side%20scan%20navigation&rows=25',
 'figshare':'https://api.figshare.com/v2/articles?resource_doi=10.4225/25/5b0cd3b139def',
 'openaire':'https://api.openaire.eu/search/datasets?keywords=MH370%20sonar&format=json&size=100',
 'b2find':'https://b2find.eudat.eu/api/3/action/package_search?q=MH370',
 'core':'https://api.openalex.org/works?search=%22MH370%22%20%22Fugro%22%20%22sonar%22&per_page=50&select=title,doi,primary_location'}
p=Path('records');p.mkdir(exist_ok=True)
def read(n):
 try:
  r=requests.get(paths[n],timeout=22)
  z=r.content
  if len(z)>9000000:raise ValueError('over limit')
  (p/n).write_bytes(z)
  return [n,paths[n],r.status_code,len(z),hashlib.sha256(z).hexdigest()]
 except Exception as exc:return [n,paths[n],type(exc).__name__,0,None]
with ThreadPoolExecutor(5)as ex:
 data=list(ex.map(read,paths))
 json.dump(data,open('manifest.json','w'),indent=1)
 for k,u,r,n,h in data:print(k,r,n)
