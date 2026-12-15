import os,csv
from pathlib import Path
from collections import Counter
r=list(csv.DictReader(open('epochs.csv')))
baseline=[v for v in csv.DictReader(open(Path(os.environ['MH_ROOT'])/'lightjoin/fits.csv'))if v['extra']=='0']
assert len(set((v['site'],v['wind'],v['bend'])for v in r))==len(r)==357
assert [{k:z for k,z in v.items() if k!='bend'}for v in r if v['bend']=='7200']==[{k:z for k,z in v.items()if k!='extra'} for v in baseline]
for t in range(4500,9901,900):
 a=[v for v in r if int(v['bend'])==t]
 print(t,Counter(v['status']for v in a),min(float(v['tmax']) for v in a),max(float(v['tmax'])for v in a))
assert all(v['joined']=='1' and v['pass_f']=='1'and v['pass_t']=='0' for v in r)
assert all(30.82<float(v['tmax'])<32.68 for v in r if v['bend']=='9000')
