from fields import *
import ctypes as ct
I=ct.c_int;D=ct.c_double;P=ct.POINTER(D)
def ptr(a):return a.ctypes.data_as(P)
class Field(ct.Structure):
 _fields_=[(k,I) for k in ['nt','ny','nx']]+[(k,P)for k in 'tyxv']
 def __init__(self,data):
  self.ref=data
  assert all(v.dtype==float and v.flags.c_contiguous for v in data)
  assert data[3].shape==tuple(map(len,data[:3]))+(2,)
  super().__init__(*map(len,data[:3]),*map(ptr,data))
solve=ct.CDLL('./rk.so').solve
solve.restype=D;solve.argtypes=[ct.POINTER(Field),ct.POINTER(Field),D,I,P]
def predict(flow,air,wind,initial,n):
 p=np.array(initial,float)
 fail=solve(Field(flow),Field(air),wind,n,ptr(p))
 if fail!=-1:return np.full(2,np.nan),fail
 return p,-1.
def km(p,q):return G.inv(*p,*q)[2]/1000
def save(name,rows):
 write(name,[{k:(f'{v:.9f}' if isinstance(v,(float,np.floating)) else v)for k,v in r.items()}for r in rows])
def main():
 verify()
 rows=[];coverage=[]
 for r in csv.DictReader(open('cohort.csv')):
  p=np.array([r['x'],r['y']],float);obs=np.array([r['lon'],r['lat']],float)
  grid=dict(fields(r));year=stamp(r['start']).year
  assert stamp(r['lost'])<stamp(r['start']) and km(p,[92.2495901109383,-35.5550457266654])<=50
  for name in ('W','H','20','23'):
   data=grid.get(name,'not available before 2010')
   info=dict(id=r['id'],start=r['start'],stop=r['stop'],model=name)
   if isinstance(data,str):
    coverage.append(dict(**info,issue=data,first='',last='',samples='',max_gap_h='',obs_inside_grid=''));continue
   t,y,x,v=data
   coverage.append(dict(**info,issue='none',first=t[0],last=t[-1],samples=len(t),max_gap_h=np.max(np.diff(t)),obs_inside_grid=int(x[0]<=obs[0]<=x[-1]and y[0]<=obs[1]<=y[-1])))
   if name=='W':continue
   for f in (0.,.012,.03):
    a,fail=predict(data,grid['W'],f,p,360);b,refine=predict(data,grid['W'],f,p,720)
    rows.append(dict(**info,wind=f,lon=a[0],lat=a[1],failed_step_h=fail,refine_fail_h=refine,error=km(a,obs),refined_error=km(b,obs),convergence=km(a,b),stationary=km(p,obs),gap=np.max(np.diff(grid['H'][0]))))
 save('predictions',rows);save('coverage',coverage)
if __name__=='__main__':main()
