from grib import *
from spanfetch import span
import calendar,csv
start=np.datetime64('2014-03-08T00')
end=start+np.timedelta64(508,'D')
six=np.timedelta64(6,'h')
a=stored()
cached=start+np.rint(a['wndt']*24).astype('timedelta64[h]')
assert (np.diff(cached)==six*2).all()
assert end==np.datetime64('2015-07-29T00')
nativeindex=np.flatnonzero((cached+six>=start-six)&(cached+six<=end+six))
timeline=np.arange(start-six,end+2*six,six)
assert np.array_equal(timeline[::2],cached[nativeindex]+six)
assert np.array_equal(nativeindex,np.arange(3,1021))
def run():
 files=[f for f in span if 'GRDhag' in f]
 assert len({str((raw/f).with_name(f+'.tmp'))for f in files})==len(files)==34
 out=dict(idx12=nativeindex,lon=a['wndx'],lat=a['wndy'],utc6=timeline,utc12=timeline[::2],day6=(timeline-start)/np.timedelta64(24,'h'),day12=(timeline[::2]-start)/np.timedelta64(24,'h'))
 summary=[];historical=[];records=[];lines=[]
 for k,code in zip('UV',(33,34)):
  kk=k.lower();wind=kk+'wnd'
  by_date={};delta={}
  with h5py.File(raw/f'{wind}.10m.gauss.2014.nc')as past,h5py.File(raw/f'{wind}.10m.gauss.2015.nc')as future:
   previous=past[wind][-1];following=future[wind][0]
  for yr in (2014,2015):
   f=h5py.File(raw/f'{wind}.10m.gauss.{yr}.nc')
   assert f.attrs['dataset_title']==b'NCEP-NCAR Reanalysis 1'
   assert f[wind].attrs['units']==b'm/s' and f[wind].attrs['level_desc']==b'10 m'
   assert f['time'].attrs['units']==b'hours since 1800-01-01 00:00:0.0'
   assert np.array_equal(np.rint(f['time'][:]),f['time'][:])
   time=np.datetime64('1800-01-01T00')+f['time'][:].astype('timedelta64[h]')
   assert np.array_equal(time,np.arange(np.datetime64(f'{yr}-01-01T00'),np.datetime64(f'{yr+1}-01-01T00'),six))
   x=np.isin(f['lon'][:],a['wndx']);y=np.isin(f['lat'][:],a['wndy'])
   assert np.array_equal(f['lon'][:][x],a['wndx']) and np.array_equal(f['lat'][:][y][::-1],a['wndy'])
   data=f[wind][:]
   assert data.shape==(1460,94,192) and np.isfinite(data).all()
   lines.append(f"{yr} {k} {f.attrs['dataset_title'].decode()}, {f.attrs['history'].decode()}, {f[wind].attrs['statistic'].decode()}, {data.dtype}, {time[0]}..{time[-1]}")
   for mo in (range(3,13) if yr==2014 else range(1,8)):
    src=f'{k}GRDhag.10.{yr%100:02d}{mo:02d}'
    blob=(raw/src).read_bytes()
    nd=calendar.monthrange(yr,mo)[1]
    n=0;diff=0.;max_q=0.;refslop=[];cached_err=[];count=0;diff_count=0;maxversion=0;tswins=[]
    for ref,h,idn,field in frames(blob):
     assert ref==dt.datetime(yr,mo,1)+dt.timedelta(hours=6*n)
     assert idn==code and h==6
     utc=np.datetime64(ref,'h');valid=utc+six
     ind=int((utc-time[0])/six)
     assert time[ind]==utc
     # Full global field verification, independent GRIB1 vs PSL NetCDF
     refgrid=data[ind]
     e=np.max(abs(field-refgrid));diff=max(diff,e)
     q=np.max(abs(np.rint(10*field)-np.rint(10*refgrid)));max_q=max(max_q,q)
     prev=np.sqrt(np.mean(((data[ind-1] if ind>0 else previous)-field)**2))
     nxt=np.sqrt(np.mean(((data[ind+1] if ind+1<len(time) else following)-field)**2))
     refslop.append(min(prev,nxt));rms=np.sqrt(np.mean((field-refgrid)**2))
     tswins.append(rms/min(prev,nxt));diff_count+=int(e>.05)
     frame=field[y,:][:,x][::-1].copy()
     assert valid not in by_date
     local_nc=np.round(refgrid[y,:][:,x][::-1].astype(float),1)
     maxversion=max(maxversion,np.max(abs(local_nc-frame)))
     delta[valid]=np.rint((frame-local_nc)*10).astype('i2')
     by_date[valid]=local_nc
     cix=np.flatnonzero(utc==cached)
     ce=np.nan
     if cix.size:
      assert cix.size==1
      ce=np.max(abs(a[wind][cix[0]]*.1-refgrid[y,:][:,x][::-1]))
      cached_err.append(ce)
      if start<=valid<end:count+=1
     records.append([src,n,utc,valid,h,int(cix[0])if len(cix)else '',int(start<=valid<end),f'{e:.10f}',f'{ce:.10f}',f'{rms:.7f}',f'{prev:.7f}',f'{nxt:.7f}',f'{np.max(abs(local_nc-frame)):.2f}'])
     n+=1
    assert n==4*nd
    summary.append([src,n,diff,max_q,len(cached_err),max(cached_err),count,np.median(refslop),diff_count,maxversion,max(tswins)])
    assert max(cached_err)<.05 and min(refslop)>.05 and max(tswins)<1,(src,summary[-1])
   f.close()
  assert len(by_date)==4*518
  out[kk+'6_ncar_minus_psl_tenths']=np.stack([delta[t]for t in timeline])
  out[kk+'6']=np.stack([by_date[t]for t in timeline]).astype('f4')
  out[kk+'12']=(a[wind][nativeindex]*.1).astype('f4')
  assert np.array_equal(out[kk+'6'][::2],out[kk+'12'])
  x=out[kk+'6'][1:-1]
  y=out[kk+'12']
  e=np.abs(x[::2]-(y[:-1]+y[1:])/2)
  assert e.max()>1
  lines.append(f'{k} valid 00/12 UTC omitted by cache. midpoint interpolation on omitted timestamps, rms {np.sqrt(np.mean(e**2)):.5f} m/s, median {np.median(e):.5f} m/s, p90 {np.percentile(e,90):.5f} m/s.')
 assert out['utc6'][1]==start and out['utc6'][-2]==end
 assert len(timeline)==2035
 assert (out['day12'][[0,-1]]==np.array([-.25,508.25])).all()
 for t in [start,np.datetime64('2015-01-01T00'),end]:
  k=np.searchsorted(out['utc12'],t)
  lines.append(f'{t} 12h index {nativeindex[k-1]}/{nativeindex[k]}, valid {out["utc12"][k-1]} / {out["utc12"][k]}, ref {cached[nativeindex[k-1]]} / {cached[nativeindex[k]]}. Exact 6h index {np.searchsorted(timeline,t)}.')
 lines.append(f'All {len(records)} GRIB messages, global scalar values {len(records)*94*192}, cached scalars {sum(s[4]for s in summary)*30*52}.')
 for file,header,rows in [('frames.csv',['source','index','ref','valid','lead_h','original_idx','in_window','max_grib_nc_ms','max_psl_cache_ms','rms_grib_psl','rms_grib_prev','rms_grib_next','max_local_version_ms'],records),('months.csv',['source','n','max_grib_nc','max_quantized','cached','max_cached_error','cached_in_window','median_6h_displaced_rms','differing_frames','max_local_delta_ms','max_rms_ratio'],summary)]:
  with open(file,'w')as ff:
   c=csv.writer(ff,lineterminator='\n');c.writerow(header);c.writerows(rows)
 Path('boundaries.txt').write_text('\n'.join(lines)+'\n')
 np.savez_compressed('valid_508.npz',**out)
 print('\n'.join(lines))
if __name__=='__main__':run()
