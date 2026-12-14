from fetch import *
def anchors():
 for y in years:
  if y==2014:continue
  for j in (50,64):
   d=dt.date(y,1,1)+dt.timedelta(days=j-1)
   for b in bands:
    p=f"SNPP_VIIRS.{d:%Y%m%d}.L3m.DAY.{'KD' if b=='Kd_490' else 'POC'}.{b}.4km.nc"
    yield f'DAY_{y}{j:03}_{b}',b,url+f'{d:%Y/%m%d}/'+p
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as ex:list(ex.map(one,anchors()))
