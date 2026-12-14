from grib import *
def verify():
 a=np.load('valid_may.npz')
 for code,k in zip((33,34),'UV'):
  entries={}
  for m in '456':
   for ref,h,idn,v in frames((raw/f'{k}GRDhag.10.140{m}').read_bytes()):
    assert idn==code and h==6
    stamp=np.datetime64(ref+dt.timedelta(hours=h),'h')
    assert stamp not in entries
    entries[stamp]=v
  g,time=source(k.lower()+'wnd')
  keepx=np.isin(g['lon'][:],a['lon'])
  keepy=np.isin(g['lat'][:],a['lat'])
  for i,t in enumerate(a['utc6']):
   assert np.max(np.abs(entries[t][keepy,:][:,keepx][::-1]-a[k.lower()+'6'][i]))<1.1e-5
  g.close()
  print(k,len(entries),'frames with +6h. All',len(a['utc6']),'valid labels match')
if __name__=='__main__':verify()
