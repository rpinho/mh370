from model import *
from zipfile import ZipFile
from io import TextIOWrapper
from pathlib import Path
import copy,sys
def read():
    path=Path('INPUTS').read_text().split()[-1]
    with ZipFile(path) as z, z.open('Case 04.csv') as f:
        rows=list(csv.DictReader(TextIOWrapper(f)))[-10:]
    times=np.array([int(r['Time(sec)']) for r in rows])
    assert times.tolist()==list(range(444,454))
    ht=np.array([int(r['Alt(ft)']) for r in rows])
    save('input.csv',[dict(t=t,ft=h,m=h*FT) for t,h in zip(times,ht)])
    return ht*FT
def simulate(x,H,E,J,m):
    # Direct reintegration from initial state using only the witness accelerations.
    track=x[:-1].reshape(-1,3)
    h,v,a=track[0]
    hs=[h];dt=1/m
    assert track[:,2].min()>=LO-1e-7 and track[:,2].max()<=HI+1e-7
    assert np.max(abs(np.diff(track[:,2])))*m<J+1e-6
    for i,u in enumerate(track[1:]):
        z=(u[2]-a)/dt
        h=h+v*dt+a*dt**2/2+z*dt**3/6
        v=v+a*dt+z*dt**2/2
        a=u[2]
        assert abs(h-u[0])<1e-5 and abs(v-u[1])<1e-6
        if (i+1)%m==0:hs.append(h)
    assert np.max(abs(np.array(hs)-H))<E+1e-5
    return np.max(abs(np.array(hs)-H))
def evalcase(H,E,J,m,outer,lagset,witness):
    model=Model(H,E,J,m,outer)
    out=model.limits()
    res=dict(n=len(H),half_ft=E/FT,J=J,m=m,method='outer' if outer else 'inner',feasible=out is not None,
        vmin='',vmax='',amin='',amax='',best0='',best1='',lag_v='',lag_a='',lag_h='',t_stop='',adverse1='',error='')
    if out is not None:
        (vmin,vmax,amin,amax),init=out
        res.update(vmin=vmin,vmax=vmax,amin=amin,amax=amax,
            adverse1=future((H[-1]-E,vmin,amin),J,1.)[0])
        for lag in lagset:
            x,b,t,_=copy.deepcopy(model).best(init,lag)
            if not outer:err=simulate(x,H,E,J,m)
            res['best'+str(lag)]=x[-1] if outer else b
            if lag==1:
                res.update(lag_v=x[-3],lag_a=x[-2],lag_h=x[-4],t_stop=t)
                if not outer:
                    res['error']=err
                    if witness is not None:
                        for k,(h,v,a) in enumerate(x[:-1].reshape(-1,3)):
                            witness.append(dict(n=len(H),half_ft=E/FT,J=J,m=m,t=454-len(H)+k/m,h=h,v=v,a=a))
    return res
def run(m,jlist,counts,out):
    H=read()
    rows=[];w=[]
    for n in counts:
        for J in jlist:
            for E in [0.,.5*FT]:
                for outer in [False,True]:
                    rows.append(evalcase(H[-n:],E,J,m,outer,[0,1],w if n==10 else None))
    save(out+'.csv',rows)
    if w:save(out+'_witness.csv',w)
    print(out,len(rows),'LP cases',len(w),'state samples')
if __name__=='__main__':
    for m in [int(x) for x in sys.argv[1:]]:
        run(m,JLIST if m in [1,16] else JLIST[:7],[2,3,10] if m==16 else [10],'mesh'+str(m))
