import numpy as np,datetime as dt
from pathlib import Path
lines=list(filter(None,Path("axes").read_text().splitlines()))[-8:]
depth,lat,lon,time=[np.fromstring(row,sep=',') for row in lines[1::2]]
def hours(day):return (dt.datetime(2014,3,day)-dt.datetime(2000,1,1)).total_seconds()/3600
if __name__=="__main__":
 for x,l,h in ((lat,-40,-30),(lon,85,101),(time,hours(8),hours(24))):
  a,b=np.searchsorted(x,[l,h]);print(a,b,x[a],x[b],np.unique(np.diff(x[a:b]).round(4))[:14]);print(np.where(np.diff(x[a:b])>3))
