"""No target scoring. Cache NCI and NOAA reanalysis tiles."""
from pathlib import Path
from datetime import date
import calendar,hashlib,time,subprocess,concurrent.futures,csv,sys
def urls():
    for i in range(16):
        y=2014+(i+2)//12;m=(i+2)%12+1;stop=calendar.monthrange(y,m)[1]-1
        for v in ('u','v'):
            yield f'{v}{y}{m:02}',f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_{y}_{m:02}.nc.dods?{v}[0:1:{stop}][0:1:0][269:1:789][299:1:1219]'
    for y in ():
        for v in ('uwnd','vwnd'):
            t0=256 if y==2014 else 0
            t1=730 if y==2016 else 1458
            yield f'{v}{y}', f'https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/surface_gauss/{v}.10m.gauss.{y}.nc.dods?{v}[{t0}:2:{t1}][44:1:73][15:1:66]'
def get(pair):
    name,url=pair
    path=dest/name
    for j in range(3):
        if path.exists() and path.stat().st_size>500000 and path.read_bytes()[:7]==b'Dataset':break
        if j:time.sleep(12*j)
        tmp=path.with_suffix('.part')
        rv=subprocess.run(['curl','--globoff','-fsS','--max-time','200',url,'-o',str(tmp)])
        if rv.returncode==0:tmp.replace(path)
    if not path.exists() or path.stat().st_size<500000:
        print(name,'failed',flush=True);return None
    b=path.read_bytes()
    print(name,len(b),flush=True)
    return [name,url,len(b),hashlib.sha256(b).hexdigest()]
if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
        jobs=list(urls())
        rows=list(pool.map(get,jobs))
    if not all(rows):raise ValueError('missing source')
    with open('sources.csv','w') as f:
        w=csv.writer(f);w.writerow(['file','url','bytes','sha256']);w.writerows(sorted(rows))
