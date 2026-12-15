"""Additional blind cross-platform check of all montage centers with substantial nonblank AUV or DHJ context."""
from fields import *
import fetch
def selection():
 return [a for a in csv.DictReader(open('sweep.csv')) if a['rank']=='1' or (float(a['threshold'])==5 and float(a['axis_ratio'])>=.35 and int(a['ring'])<=8 and int(a['peaks'])>=5)]
def selected():
 for a in selection():
  name=f"{a['block']}_{int(float(a['threshold']))}_{a['rank']}"
  yield name,(float(a['lon']),float(a['lat']),{})
def supplement():
 fetch.contacts=dict(selected())
 for i in [0,2]:
  r=raster(i)
  print(i,sorted(set((round(a/1e6,3),b) for n,b,a,c in missing(r) if c>550)))
def add(r,start,size):
 row=scan(r,start,size)
 with open('extra_ranges.csv','a') as f:csv.writer(f).writerow(row)
def partial():
 fetch.contacts=dict(selected())
 for i in [0,2]:
  r=raster(i)
  for num,s,length,*_ in csv.reader(open('ranges.csv')):
   if int(num)==i and (i!=0 or int(s)!=216000000):add(r,int(s),int(length))
if __name__=='__main__':
 if 'local' in sys.argv:partial()
 if 'online' in sys.argv:
  fetch.contacts=dict(selected());r=raster(0)
  for k in sys.argv[2:]:
   s,length=map(int,k.split(':'));add(r,s*1000000,length*1000000)
 supplement()
