import sys, csv
sys.path.insert(0,'../../markregiondrift/src')
from go import *
s=(src/'switch.c').read_text()
key='            for(int j=0;j<nr;j++){'
assert s.count(key)==s.count('double *regions){')==1
s=s.replace('double *regions){','double *regions,double *trace){').replace(key,'''            if(m%4==2){int j=(m/4)*n*2+i*2;trace[j]=x;trace[j+1]=y;}
'''+key)
with f.tempfile.TemporaryDirectory()as tmp:
 p=Path(tmp)/'trace.c';p.write_text(s)
 lib=p.with_suffix('.so')
 f.subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC',p,'-lm','-o',lib],check=True)
 trace=f.c.CDLL(str(lib)).switchflow
 trace.argtypes=f.solver.switchflow.argtypes+[f.DP];trace.restype=None
expected={(r['grid'],r['law'],int(r['seed']),r['region']):r['sha256'] for r in csv.DictReader(open('../../markregiondrift/src/results.csv')) if r['prior']=='strip'}
def ptr(a):return a.ctypes.data_as(f.DP)
def job(t):
 tag,law,seed,region=t
 n=2048;u=(np.arange(n)+np.random.default_rng(seed+7).random(n))/n
 q,xy=source['strip',region]
 out=np.full((n,11),np.inf);out[:,:2]=xy[np.searchsorted(np.cumsum(q),u)];out[:,2:4]=0;out[:,-1]=-1
 reg=np.array([[55.5,-21.1,508.],[60,-21.1,508.]])
 tr=np.full((508,n,2),np.nan)
 theta=10 if law=='left10' else 20
 trace(currents[tag],currents['coarse'],509,wind,wave,1,0,n,ptr(out),seed,1/72,2032,.25,100,0,theta,0 if law=='wave' else .1,theta,0,1,2,ptr(reg),ptr(tr))
 assert hashlib.sha256(out.tobytes()).hexdigest()==expected[t],t
 keep=out[:,6]<=100
 print(*t,keep.sum(),flush=True)
 return np.tile(t,(keep.sum(),1)),out[keep],tr[:,keep].transpose(1,0,2)
source=origins();currents,wind,wave=load()
assert len(expected)==72
with ThreadPoolExecutor(4)as pool: a,b,c=map(np.concatenate,zip(*pool.map(job,expected)))
np.savez('../tracks.npz',info=a,end=b,xy=c)
