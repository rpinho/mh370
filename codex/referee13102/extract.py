from pathlib import Path
import os,sys,hashlib
root=Path('../../../outputs/mh370').resolve();base=Path('../..').resolve()/'flight13102'/'deliver'
os.environ['BASE']=str(root);os.environ['SO']=str((base.parent/'walk.so').resolve())
sys.path.insert(0,str(base))
import polar
import numpy as np
tr,diag=polar.build(200,217,step=.04,poststep=.04,hold_override=34,slope=1.)
from contextlib import chdir
with chdir(base):fields=polar.winds()
out={'tab':tr}
for k,(a,b)in fields.items():
 if k=='still':continue
 out[k]=a;out[k+'axes']=b
np.savez_compressed('locked.npz',**out)
files=[base/x for x in ['model.py','polar.py','wind.npz','walk.cpp']]+[root/'reach25'/(m+'_'+v+'.txt')for m in ('R1','R2')for v in ('hgt','uwnd','vwnd')]+[root/p for p in ['fastcheck/prior.py','dynamics/glide.py','fastcheck/signals.py']]
Path('anchors.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root.parent.parent))+'\n'for p in files))
print(tr.shape,diag)
