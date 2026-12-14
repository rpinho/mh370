from pathlib import Path
import numpy as np,hashlib,json
import pandas as pd
file=Path('../../marksstref/usf/feb_all.csv')
assert hashlib.file_digest(file.open('rb'),'sha256').hexdigest()==json.load(open('../../marksstref/usf/index.json'))['files'][1]['content_details']['sha256_hash']
pos=np.zeros((50000,309,2),np.float32);n=0
for df in pd.read_csv(file,chunksize=309*1000,usecols=[0,1,2,4]):
 a=df.to_numpy().reshape(-1,309,4)
 stop=n+len(a)
 assert (a[:,:,0]==np.arange(n+1,stop+1)[:,None]).all() and (a[:,:,3]==1424822400+43200*np.arange(309)).all()
 pos[n:stop]=a[:,:,1:3];n=stop
assert n==50000
np.save('../positions.npy',pos)
