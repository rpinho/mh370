from align import *
import csv,json
def files():
 out={}
 for k,_,u in json.load(open('ocean.json')):
  p=Path('../raw')/Path(u).name
  assert p.read_bytes()[:8]==b'\x89HDF\r\n\x1a\n'
  y=Path('../../dnb1855/raw')/k
  assert hashlib.sha256(y.read_bytes()).hexdigest()+'  '+k in Path('RAW_C2').read_text()
  out[int(k.split('.')[1][5:])]=(p,y)
 return out
def main():
 peers=list(csv.DictReader(open('peers.csv')))
 ids=np.array([int(p['id']) for p in peers])
 raw=np.empty((len(ids),11,31),dtype='i2')
 rad=np.empty_like(raw,dtype='f4')
 ped=np.empty_like(raw,dtype='f4')
 ped2=np.empty_like(raw,dtype='f4')
 for day,(p,y) in files().items():
  f=h5py.File(p);g=h5py.File(y)
  assert f.attrs['orbit_number'][0]==g.attrs['orbit_number'][0]
  a=f['scan_line_attributes'];b=g['scan_line_attributes'];i=match(a['scan_start_time'][:],b['scan_start_time'][:])
  assert np.all(a['HAM_side'][:][i]==(b['scan_state_flags'][:]&1))
  print(day,p.name,len(i),i.min(),i.max(),len(a['scan_start_time']),np.unique(i-np.arange(len(i))),flush=True)
  x=f['earth_view_data/EV_DNB_HGS'][:][i,::-1].reshape(-1,4064)
  z=g['observation_data/DNB_observations'][:]
  side=a['HAM_side'][:][i]
  mask=(b['scan_quality_flags'][:]==0)
  for n,pt in enumerate(peers):
   if int(pt['doy'])!=day:continue
   rr=int(pt['i']);cc=int(pt['j'])
   assert int(pt['mirror'])==side[rr//16]
   assert abs(float(pt['raw'])-z[rr,cc].astype(float)*1e9)<0.00001
   row=slice(rr-5,rr+6);col=slice(cc-15,cc+16)
   raw[n]=x[row,col];rad[n]=z[row,col]
   for q,r in enumerate(range(rr-5,rr+6)):
    # Match raw detector and mirror. Exclude the entire target scan. Handle patches crossing scan boundaries.
    k=r//16
    d=np.where((side==side[k])&mask&(np.arange(len(i))!=k))[0]
    v=x[d*16+r%16,col].astype(float)
    v[v<0]=np.nan
    v-=np.nanmedian(v,axis=1)[:,None]
    ped[n,q]=np.nanmedian(v,axis=0)
    ped2[n,q]=np.nanmean(np.clip(v,-6,6),axis=0)
  f.close();g.close()
 print('raw/rad overall',raw.min(),raw.max(),rad.min(),rad.max())
 assert raw.min()>=0 and np.isfinite(ped).all()
 np.savez_compressed('chips.npz',ids=ids,x=raw,r=rad,ped=ped,ped2=ped2)
if __name__=='__main__':main()
