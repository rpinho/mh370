from external import *
span={}
for year in (2014,2015):
 span[f'list{year}']=f'https://gdex.ucar.edu/datasets/d090000/filelist/62{year}'
 for k in 'uv':
  f=f'{k}wnd.10m.gauss.{year}.nc'
  span[f]='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/'+f
 for m in (range(3,13) if year==2014 else range(1,8)):
  for k in 'UV':
   f=f'{k}GRDhag.10.{year%100:02d}{m:02d}'
   span[f]=f'https://data.gdex.ucar.edu/d090000/2D/{year}/'+f
def retrieve(z):
 f,u=z
 if not(raw/f).exists():
  for i in range(3):
   try:
    get((f,u));break
   except Exception as e:
    print(f,e,flush=True)
    if i==2:raise
 if 'GRDhag' in f:
  assert u in (raw/f"list20{f[-4:-2]}").read_text()
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4)as e:
  list(e.map(retrieve,[q for q in span.items()if q[0].startswith('list')]))
  list(e.map(retrieve,[q for q in span.items() if 'GRDhag' in q[0]]))
  list(e.map(retrieve,[q for q in span.items()if q[0].endswith('.nc')]))
