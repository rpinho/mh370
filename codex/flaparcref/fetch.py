from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,hashlib
sources={'ashton':'https://www.cambridge.org/core/services/aop-cambridge-core/content/view/D2D1C4C99E7BFDE35841CFD70081114A/S037346331400068Xa.pdf/div-class-title-the-search-for-mh370-div.pdf','logs':'https://www.mot.gov.my/en/Laporan%20MH%20370/MH370%20Data%20Communication%20Logs.pdf'}
sources['dst']='https://www.prl.res.in/~library/gpdf/e-books/Springer_e-books/Bayesian%20Methods%20in%20the%20Search%20for%20MH370%202016.pdf'
def acquire(k):
 f=Path('../raw')/(k+'.pdf')
 if not f.exists():
  r=requests.get(sources[k],timeout=45);r.raise_for_status()
  assert r.content[:4]==b'%PDF',r.content[:50]
  f.write_bytes(r.content)
 print(k,hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(acquire,sources))
