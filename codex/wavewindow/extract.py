from pathlib import Path
import datetime as dt, json, csv, hashlib
import eccodes as ec, numpy as np
raw=Path('../raw')
def noaa(h):
 d=dt.datetime(2026,12,6)+dt.timedelta(hours=h)
 fields=[]
 with (raw/f'{h}.wave').open('rb')as f:
  for j in range(2):
   g=ec.codes_grib_new_from_file(f)
   read=lambda k:ec.codes_get(g,k)
   assert read('validityDate')==int(d.strftime('%Y%m%d')) and read('validityTime')==d.hour*100
   assert read('shortName')==['swh','perpw'][j]
   assert read('units')==['m','s'][j]
   assert read('Ni')==1440 and not read('iScansNegatively') and not read('jScansPositively')
   assert read('longitudeOfFirstGridPointInDegrees')==0.
   assert read('iDirectionIncrementInDegrees')==read('jDirectionIncrementInDegrees')==.25
   v=ec.codes_get_values(g).reshape(read('Nj'),read('Ni'))
   yi=np.rint(4*(read('latitudeOfFirstGridPointInDegrees')-yn)).astype(int)
   xi=np.rint(4*xn).astype(int)
   Q=v[np.ix_(yi,xi)]
   for x,y in [(0,0),(len(xn)-1,len(yn)-1),(2,4)]:
    test=ec.codes_grib_find_nearest(g,float(yn[y]),float(xn[x]))[0]
    # ecCodes nearest point reports longitude shifted by ~0.000004 degrees.
    assert test['index']==yi[y]*read('Ni')+xi[x] and test['value']==Q[y,x]
    assert abs(test['lat']-yn[y])+abs(test['lon']-xn[x])<1e-5
    assert 0<=test['distance']<.001
   fields.append(Q)
   ec.codes_release(g)
  assert not f.read(1)
 return fields
def main():
 for r in csv.DictReader(open('sources.csv')):
  assert hashlib.sha256((raw/r['file']).read_bytes()).hexdigest()==r['sha256']
 v=np.array([noaa(t)for t in tn])
 g=np.full((192,2,len(ye),len(xe)),np.nan)
 dates=[(dt.datetime(2026,12,6)+dt.timedelta(hours=k)).strftime('%Y-%m-%dT%H:%M')for k in range(192)]
 for path in raw.glob('ecmwf*.json'):
  for a in json.loads(path.read_bytes()):
   assert a['utc_offset_seconds']==0 and a['hourly']['time']==dates and a['hourly_units']['wave_height']=='m'
   i=list(xe).index(a['longitude']);j=list(ye).index(a['latitude'])
   g[:,:,j,i]=np.array([a['hourly'][k] for k in ('wave_height','wave_peak_period')]).T
 assert np.isfinite(g).all()and np.isfinite(v).all()
 assert 0<v.min()<v.max()<60 and 0<g.min()<g.max()<60
 np.savez_compressed('waves.npz',noaa=v,ecmwf=g,xn=xn,yn=yn,tn=tn,xe=xe,ye=ye,te=np.arange(192))
xn=np.arange(90.5,93.51,.25);yn=np.arange(-36,-33.99,.25);tn=list(range(0,187,3))
xe=xn[::2];ye=yn[::2]
if __name__=='__main__':main()
