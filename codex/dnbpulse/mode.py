from measure import *
def main():
 slots={r['slot']:r for r in csv.DictReader(open('slots.csv'))}
 selected=json.load(open('more.json'))
 hashes=[];allx=[];allt=[]
 for t,url in selected:
  row=slots[t];p=Path('../../dnbblind/raw')
  A=Path('../raw')/url.split('/')[-1];B=p/row['radiance'];C=p/row['geo']
  for source in [A,B,C]:
   with source.open('rb')as f:hashes.append(hashlib.file_digest(f,'sha256').hexdigest()+'  '+str(source))
  with h5py.File(A)as u,h5py.File(B)as f,h5py.File(C)as g:
   s=slice(1267,1341);d=f['observation_data'];h=g['geolocation_data']
   ss=u['scan_line_attributes'];sf=f['scan_line_attributes']
   starts=sf['scan_start_time'][:];times=ss['scan_start_time'][:]
   idx=np.abs(starts[:,None]-times[None,:]).argmin(1)
   assert len(set(idx))==len(idx) and np.all(abs(starts-times[idx])<.001)
   mirror=ss['HAM_side'][:][idx];assert (mirror==(sf['scan_state_flags'][:]&1)).all()
   x=u['earth_view_data/EV_DNB_HGS'][:,:,s][idx,::-1].reshape(-1,74)
   valid=(d['DNB_quality_flags'][:,s]==0)&(h['quality_flag'][:,s]==0)&(x>=0)&(x<=4095)
   clear=(sf['scan_quality_flags'][:]==0)&(g['scan_line_attributes/scan_quality'][:]==0)
   ok=minimum_filter(valid,size=11,mode='constant',cval=0)&clear.repeat(16)[:,None]&(h['lunar_zenith'][:,s]>10000)
   sea=minimum_filter(np.isin(h['land_water_mask'][:,s],[0,6,7]),size=11,mode='constant',cval=0)
   i,j=np.where(ok&(x==maximum_filter(x,5)))
   z=chips(x,i,j);amp=z[:,5,5]-np.median(z[:,ring],axis=1)
   ix=amp>=15
   i,j=i[ix],j[ix]
   print(t,ix.sum(),sea[i,j].sum(),flush=True)
   allx.append(z[ix])
   allt.append(np.c_[i*0+int(t),i,j+1267,mirror[i//16],sea[i,j],h['longitude'][:,s][i,j],h['latitude'][:,s][i,j]])
 np.savez_compressed('mode9.npz',x=np.concatenate(allx),meta=np.concatenate(allt))
 Path('MODE_RAW').write_text('\n'.join(hashes)+'\n')
if __name__=='__main__':main()
