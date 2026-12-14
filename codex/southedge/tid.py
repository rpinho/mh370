import numpy as np,hashlib,subprocess
from pathlib import Path
url='https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc'
h=Path('../../provenance/parts/T26/0-1043740').read_bytes()
assert h[:4]==b'CDF\x01'
a=np.frombuffer(h,dtype='>f8',offset=6940,count=43200)
b=np.frombuffer(h,dtype='>f8',offset=6940+43200*8,count=86400)
u,v=np.searchsorted(a,[-38.055,-37.98]);i,j=np.searchsorted(b,[89.85,89.96])
x,y=[1043740+int(q)*86400 for q in (u,v)]
buf=subprocess.check_output(['curl','--retry','1','--max-time','40','--max-filesize',str(y-x),'-fsSL','-r',f'{x}-{y-1}',url])
print(x,y,hashlib.sha256(h).hexdigest(),hashlib.sha256(buf).hexdigest())
z=np.frombuffer(buf,'i1').reshape(-1,86400)[:,i:j]
print(np.unique(z,return_counts=True))
np.savez_compressed('tid.npz',lon=b[i:j],lat=a[u:v],z=z)
