from cut import *
def main():
 rows=list(csv.DictReader(open('slots.csv')))
 slots=[];reports=[]
 for row in rows:
  p=Path('../../dnbblind/raw')
  with h5py.File(p/row['radiance'])as f,h5py.File(p/row['geo'])as g:
   s=slice(1267,1341);d=f['observation_data'];h=g['geolocation_data']
   a=d['DNB_observations'][:,s]*1e9
   valid=(d['DNB_quality_flags'][:,s]==0)&(h['quality_flag'][:,s]==0)
   clear=(f['scan_line_attributes/scan_quality_flags'][:]==0)&(g['scan_line_attributes/scan_quality'][:]==0)
   ok=minimum_filter(valid,size=11,mode='constant',cval=0)&clear.repeat(16)[:,None]&(h['lunar_zenith'][:,s]>10000)
   sea=minimum_filter(np.isin(h['land_water_mask'][:,s],[0,6,7]),size=11,mode='constant',cval=0)
   i,j=np.where(ok&(a==maximum_filter(a,5))&(a>0.5))
   z=chips(a,i,j);amp=z[:,5,5]-np.median(z[:,ring],axis=1)
   ix=(amp>=1)&(i%16>=3)&(i%16<=12)
   ocean=ix&sea[i,j]
   count=int(ocean.sum());other=int(ix.sum())
   print(row['slot'],count,other,flush=True)
   if count:slots.append(row['slot'])
   reports.append([row['slot'],count,other])
 json.dump(reports,open('screen.json','w'),indent=1)
 print(slots)
if __name__=='__main__':main()
