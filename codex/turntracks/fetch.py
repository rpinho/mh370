from pathlib import Path
import subprocess,json,concurrent.futures,urllib.parse
root=Path('../raw');root.mkdir(exist_ok=True)
u='https://www.arcgis.com/sharing/rest/search?f=json&num=100&q='
ecat='https://ecat.ga.gov.au/geonetwork/srv/api/records/'
urls={n:u+urllib.parse.quote(q)for n,q in [('arc','MH370'),('fugro','"Fugro Equator"'),('arc2','"MH370" owner:GeoscienceAustralia'),('arc3','"MH370" type:"Feature Service"')]}
urls.update({'optimal':ecat+'0bf01609-fde2-3d9c-e054-00144fdd4fa6/formatters/xml','back':ecat+'1c8691f4-d7a0-c4f2-e053-10a3070adc83/formatters/xml','pid':'https://pid.geoscience.gov.au/dataset/ga/100315','datacite':'https://api.datacite.org/dois?query=MH370&page%5Bsize%5D=100','nci':'https://geonetwork.nci.org.au/geonetwork/srv/eng/q?any=MH370&from=1&to=100','ga':'https://ecat.ga.gov.au/geonetwork/srv/eng/q?any=MH370&from=1&to=100','crossref':'https://api.crossref.org/works?query=MH370+Fugro&rows=30','aodn':'https://catalogue.aodn.org.au/geonetwork/srv/eng/q?any=MH370&from=1&to=100'})
def fetch(kv):
 k,v=kv
 f=root/k
 if f.exists():return
 a=subprocess.run(['curl','-fsSL','--max-time','40','--retry','1','--max-filesize','20000000',v,'-o',str(f)+'.tmp','-w','%{url_effective} %{http_code}'],capture_output=True,text=True)
 if a.returncode==0:Path(str(f)+'.tmp').rename(f)
 (root/(k+'.log')).write_text(a.stdout+' '+a.stderr)
 print(k,a.returncode,a.stdout,flush=True)
def run(pairs):
 with concurrent.futures.ThreadPoolExecutor(5)as pool:list(pool.map(fetch,pairs.items()))
if __name__=='__main__':run(urls)
