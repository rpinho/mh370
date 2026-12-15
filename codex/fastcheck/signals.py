"""Conditional timing and offset estimates in the Ashton reference convention."""
import sys,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dynamics'),str(ROOT/'timing')]
from history import *
import timing
def obs(t,x,y,h,ve,vn,sink):
    s=satpath(t-30.584)
    v=satpath(t-30.584,nu=1)
    pos=np.asarray(XYZ.transform(x,y,h))
    nominal=np.asarray(XYZ.transform(x,y,0.))
    rn=42164000*np.array([m.cos(64.5*D),m.sin(64.5*D),0])
    los=lambda a:a/np.linalg.norm(a)
    U=np.array([m.cos(x*D)*m.cos(y*D),m.sin(x*D)*m.cos(y*D),m.sin(y*D)])
    E=np.array([-m.sin(x*D),m.cos(x*D),0])
    N=np.cross(U,E)
    speed=ve*E+vn*N
    f0=112+(1646652500*(los(s-pos)@(speed-v)-los(rn-nominal)@speed)
            -3615152500*(los(s-PERTH)@v))/299792458.
    k=los(s-pos)@U*1646652500/299792458.
    b=2e6*(np.linalg.norm(s-pos)+np.linalg.norm(s-PERTH))/299792458.-495679
    return b,f0-k*sink,f0,k
def cas(h,v):
    p,rho,a=atmos(h)
    M=v/a; qc=p*((1+.2*M*M)**3.5-1)
    return 340.294*m.sqrt(5*((1+qc/101325)**(2/7)-1))/K
def save(name,rows):
    with open(Path(__file__).resolve().parent/f'{name}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
def screen():
    rows=[]
    with open(ROOT/'frontier'/'paths.csv') as f:
      for row in csv.DictReader(f):
        site=row.pop('site')
        q={k:float(v) for k,v in row.items()}
        if q['z']!=-1 or q['heading']!=225 or q['miss_m']>.01:continue
        case=timing.Case(track=q['heading'],h=q['alt_m'],kt=q['kt'])
        y=q['initial_lat'];x,x2,y2,h2=timing.pair(y,case,-1)[:4]
        u=case.kt*K
        w=case.sink*FPM
        ve=u*m.sin(case.track*D);vn=u*m.cos(case.track*D)
        t0=obs(0,x,y,case.h,ve,vn,w);t1=obs(DELTA,x2,y2,h2,ve,vn,w)
        xx,yy=walk(x,y,np.linspace(0,-PREV*ve,301),np.linspace(0,-PREV*vn,301),np.full(301,case.h))
        p=obs(-PREV,xx,yy,case.h,ve,vn,0)
        lateral=u*q['rate_dps']*D/G
        avg=h2/q['T']
        rows.append(dict(site=site,h0=case.h,rate=q['rate_dps'],t_0011_us=p[0],f_0011_Hz=p[1],t1_us=t0[0],t2_us=t1[0],
          f1_Hz=t0[1],f2_Hz=t1[1],need_sink1_fpm=(t0[2]-182)/t0[3]/FPM,need_sink2_fpm=(t1[2]+2)/t1[3]/FPM,
          need_mean_fpm=avg/FPM,cas2=cas(h2,m.hypot(u,w)),cas_terminal_min=cas(0,u),
          bank_level=m.atan(lateral)/D,n_level=m.hypot(1,lateral),need_mean_tas_kt=m.hypot(avg,u)/K,
          mean_loss_over_path=h2/(m.hypot(avg,u)*q['T'])))
    save('conditional',rows)
    for s in rows:print(s['site'],np.round(list(s.values())[1:],2))
if __name__=='__main__':screen()
