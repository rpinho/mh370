from phases import *
from checks import simulate
import json

def run():
    simulate()
    g=cone()
    with open('bounds.json','w') as f:json.dump(g,f,indent=2);f.write('\n')
    tests=[('shared','coherent',0.,0.),('drift','coherent',.025,0.),('free','free',.025,0.),('extra10','free',.05,10.)]
    rows=[];windows=[]
    for k,s,path in paths():
        for method in ['w1','w2','w4','w8','pchip','cubic']:
            T,ivs=envelope(path,method,16)
            for tag,mode,pad,ext in tests:
                valid=necessary(ivs,g,mode,pad,ext)
                ok=valid.any(0)
                r=nearest(T,ok,s)
                starts=np.flatnonzero(ok&~np.r_[False,ok[:-1]])
                ends=np.flatnonzero(ok&~np.r_[ok[1:],False])
                for a,b in zip(starts,ends):
                    windows.append([k,tag,method,T[a,0],T[b,2],int(valid[0,a:b+1].any()),int(valid[1,a:b+1].any())])
                if r:
                    assert r[1]>0
                    _,fun=velocities(path,method)
                    def refine(L,R,depth):
                        if not depth:return L
                        M=(L+R)/2.
                        intervals=np.array([[L,(L+M)/2,M],[M,(M+R)/2,R]])
                        a=fun(intervals);b=fun(intervals+GAP)
                        mask=necessary(tuple(hull(w) for w in (a,b,a-b)),g,mode,pad,ext).any(0)
                        for sub in intervals[mask]:
                            result=refine(sub[0],sub[2],depth-1)
                            if result is not None:return result
                        return None
                    r=None
                    for sub in T[ok]:
                        result=refine(sub[0],sub[2],11)
                        if result is not None:
                            r=[result-s]
                            break
                rows.append([k,tag,method,s,None if not r else r[0]])
    def write(f,header,values):
        with open(f+'.csv','w') as out:
            w=csv.writer(out,lineterminator='\n');w.writerow(header.split())
            for r in values:w.writerow(r)
    write('offsets','case scenario method reference earliest_lower_s',rows)
    write('windows','case scenario method from_s until_s cold warm',windows)
    for k in range(1,11):
        print(k,[min([round(r[-1],3) for r in rows if r[0]==k and r[1]==tag and r[-1]!=None],default=None) for tag,*_ in tests])
if __name__=='__main__':run()
