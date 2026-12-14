import requests,concurrent.futures
from pathlib import Path
u={'inmarsat.pdf':'https://www.cambridge.org/core/services/aop-cambridge-core/content/view/D2D1C4C99E7BFDE35841CFD70081114A/S037346331400068Xa.pdf/the-search-for-mh370.pdf','review.pdf':'https://www.atsb.gov.au/sites/default/files/media/5772107/ae2014054_final-first-principles-report.pdf'}
def get(n):
 p=Path('raw')/n
 if p.exists():return
 try:
  r=requests.get(u[n],timeout=25);print(n,r.status_code,len(r.content),flush=True)
  if r.content.startswith(b'%PDF'):p.write_bytes(r.content)
 except Exception as e:print(str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2)as pool:list(pool.map(get,u))
