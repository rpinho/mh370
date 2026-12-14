from pathlib import Path
import numpy as np,datetime as dt,hashlib,json,sys
def read(path):
 s=Path(path).read_bytes()
 obj=json.loads(s[6:-1])
 r=obj['data']['ARMADA 86 05']
 return r
raw=Path('../../fixfresh/new.js')
assert hashlib.sha256(raw.read_bytes()).hexdigest()=='36652fef0e8c4834ad14dcd6c896d52d48a554debdd8e62d5f6fb08fd9d5a418'
a=read(raw);b=a
if len(sys.argv)>1:
 b=read(sys.argv[1])
 assert b[:len(a)]==a
t0=dt.datetime(2026,12,6,tzinfo=dt.timezone.utc)
out=[]
for r in b:
 t=dt.datetime.fromisoformat(r[0])
 if t<t0:continue
 assert t==t0+dt.timedelta(minutes=30*len(out))
 out.append([r[2],r[1]])
assert 369<=len(out)<=373
np.save('positions.npy',np.array(out))
print(len(out),t)
