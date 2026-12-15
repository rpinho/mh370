from pathlib import Path
import csv,sys,os,json,hashlib
import numpy as np,pyproj
from functools import lru_cache
work=Path(__file__).resolve().parent
os.chdir(work)
root=work.parent
sys.path.insert(1,str(root/'north'))
from index import Raster,idx
geo=pyproj.Geod(ellps='WGS84')
def points():
 for a in csv.DictReader(open('southern_starts.csv')):
  for name in ['first','landing']:
   k=a['name'][-4:]+'_'+name
   yield k,float(a[name+'_lon']),float(a[name+'_lat'])
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
@lru_cache(None)
def raster(i,l=0):
 os.chdir(root/'north')
 try:return Raster(i,l)
 finally:os.chdir(work)
if __name__=='__main__':
 for name,x,y in points():
  def probe(i):
   r=raster(i,3);a=raster(i);b=idx(a,x,y)
   if b is None:return '-'
   v=int(r.sample(np.array([x]),np.array([y]))[0])
   return f'{v}/{int(a.p[325][b])}@{int(a.p[324][b])/1e6:.2f}'
  print(name,*(probe(i) for i in (1,0,2,3)))
