from gain import gain, check
from measure import *
def main():
 slots={r['slot']:r for r in csv.DictReader(open('slots.csv'))}
 selected=json.load(open('more.json'));rows=[];allx=[];allt=[]
 for t,url in selected:
  row=slots[t];p=Path('../../dnbblind/raw')
  A=Path('../raw')/url.split('/')[-1];B=p/row['radiance'];C=p/row['geo']
  with h5py.File(A)as u,h5py.File(B)as f,h5py.File(C)as g:
   d=f['observation_data'];h=g['geolocation_data']
   ss=u['scan_line_attributes'];sf=f['scan_line_attributes']
   starts=sf['scan_start_time'][:];times=ss['scan_start_time'][:]
   idx=np.abs(starts[:,None]-times[None,:]).argmin(1)
   assert len(set(idx))==len(idx) and np.all(abs(starts-times[idx])<.001)
   mirror=ss['HAM_side'][:][idx];assert (mirror==(sf['scan_state_flags'][:]&1)).all()
   rad=d['DNB_observations'][:]*1e9
   mask=(d['DNB_quality_flags'][:]==0)&(h['quality_flag'][:]==0)&np.isin(h['land_water_mask'][:],[0,6,7])&(rad>=0)&(rad<4e7)
   clear=(sf['scan_quality_flags'][:]==0)&(g['scan_line_attributes/scan_quality'][:]==0)
   ok=minimum_filter(mask,size=11,mode='constant',cval=0)&clear.repeat(16)[:,None]&(h['lunar_zenith'][:]>10000)
   mask=np.zeros(ok.shape,dtype='u1')
   for code,key in [(1,'HGS'),(2,'MGS'),(4,'LGS')]:
    q=u['earth_view_data/EV_DNB_'+key][:][idx,::-1].reshape(-1,4064)
    mask+=(q>=0)*np.uint8(code)
    if code==1: packed=gain(q)
   assert np.all(mask[ok]==1)
   mask=packed
   lat=h['latitude'][:];lon=h['longitude'][:];saa=(lat>=-45)&(lat<0)&(lon>=-70)&(lon<=-10)
   for key,z in [('southAtlantic',saa),('rest',~saa)]:
    w=ok&z
    counts=np.bincount(mask[w],minlength=8)
    rows.append([t,key,int(w.sum()),*list(counts)])
   i,j=np.where(ok&(rad==maximum_filter(rad,size=5))&(rad>=.30))
   kept=[]
   for k in range(0,len(i),8192):
    v=chips(rad,i[k:k+8192],j[k:k+8192])
    b,s,c,m,up,down,ff=stats(v)
    kept.append((s>0)&(c>=s*8))
   if not kept: continue
   l=np.concatenate(kept);i=i[l];j=j[l]
   print(t,len(i),np.bincount(mask[i,j],minlength=8),flush=True)
   allt.append(np.c_[i*0+int(t),i,j,lon[i,j],lat[i,j],saa[i,j],mask[i,j],mask[i+1,j],mask[i-1,j],mask[i,j-1],mask[i,j+1]])
   allx.append(chips(rad,i,j))
 np.savez_compressed('stages.npz',meta=np.concatenate(allt),x=np.concatenate(allx))
 with open('stagecounts.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['slot','region','centers','none','H','M','HM','L','HL','ML','HML']);w.writerows(rows)
if __name__=='__main__':main()
