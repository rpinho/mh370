from native import *
# A separate, explicitly labeled product. Do not mutate or replace upstream files.
a=stored()
ix=np.arange(110,177)
ts=a['wndt'][ix]+.25
start=np.datetime64('2014-03-08T00')
fields=dict(lon=a['wndx'],lat=a['wndy'],idx12=ix,day12=ts,utc12=start+(ts*24).astype('timedelta64[h]'))
for k in ('u','v'):
 f,time=source(k+'wnd')
 labels=time+np.timedelta64(6,'h')
 valid=(labels>=fields['utc12'][0])&(labels<=fields['utc12'][-1])
 yy=np.isin(f['lat'][:],fields['lat'])
 xx=np.isin(f['lon'][:],fields['lon'])
 fields['utc6']=labels[valid]
 fields['day6']=(fields['utc6']-start)/np.timedelta64(24,'h')
 fields[k+'6']=f[k+'wnd'][np.flatnonzero(valid)][:,yy,:][:,::-1,xx].copy()
 fields[k+'12']=(a[k+'wnd'][ix]*.1).astype('f4')
 f.close()
 assert np.array_equal(fields['utc6'][::2],fields['utc12'])
 assert np.array_equal(fields['day6'][::2],fields['day12'])
 assert abs(fields[k+'6'][::2]-fields[k+'12']).max()<1.1e-5
 assert fields['utc6'][3]==np.datetime64('2014-05-01T00')
np.savez_compressed('valid_may.npz',**fields)
