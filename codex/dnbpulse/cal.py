from gain import gain, check
from cut import *
def read():
 check()
 out=[]
 for p in [Path('../raw/SNPP_VIIRS.20140307T182400.L1A.nc'),Path('../../dnbalt/raw/SNPP_VIIRS.20140307T185400.L1A.nc')]:
  f=h5py.File(p)
  valid=f['scan_line_attributes/HAM_side'][:]<2
  a=f['earth_view_data']
  v=[a['EV_DNB_'+k][:][valid]for k in ('HGS','MGS','LGS')]
  fields=np.bincount(sum((x>=0)*2**j for j,x in enumerate(v)).ravel(),minlength=8)
  tags=np.bincount(gain(v[0]).ravel(),minlength=8)
  out.append([*fields,*tags])
  if '182400' in p.name:assert fields[1]>0 and tags[2]>0 and tags[4]>0
  if '185400' in p.name:assert (gain(v[0][54,5:7,1309:1312])==1).all()
  if '185400' in p.name:
   assert np.all(v[0][54,5:7,1309:1312]==[[358,368,361],[357,383,354]])
   assert np.all(v[1][54,5:7,1309:1312]==-999) and np.all(v[2][54,5:7,1309:1312]==-999)
 np.savetxt('cal.csv',np.array(out),fmt='%d',delimiter=',',header='none,H,M,HM,L,HL,ML,HML,packedNone,packedH,packedM,packedHM,packedL,packedHL,packedML,packedHML',comments='')
if __name__=='__main__':read()
