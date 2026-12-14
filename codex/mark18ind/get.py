from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys
def get(l):
    n,u=l.strip().split('\t')
    f=Path('raw')/n
    if f.is_file():return
    s=subprocess.run(['curl','--http1.1','-LsS','--max-time','90','--retry','1','-w','%{http_code} %{url_effective} %{size_download}',u,'-o',str(f)],capture_output=True,text=True)
    print(n,s.stdout,s.stderr.strip(),flush=True)
    if s.returncode or not s.stdout.startswith('200 ') or (n.endswith('pdf') and not f.read_bytes().startswith(b'%PDF')):f.unlink(missing_ok=True)
with ThreadPoolExecutor(3) as p:list(p.map(get,Path(sys.argv[1]).read_text().splitlines()))
