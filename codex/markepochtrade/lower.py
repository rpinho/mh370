from project import *
from certify import bound,find
from collections import Counter
trial={'exact':{'chart':Q('8.478'),'surface':Q('8.478'),'altitude':Q('8.473')},
       'rounded':{'chart':Q('6.805'),'surface':Q('6.805'),'altitude':Q('6.800')}}
def check(row,t,C,J,E,l,r,U,k):
    # Lower bound on δ at endpoint, inclusive of worst interior velocity interpolation.
    gap=138-sum(map(abs,C))*J*(r-l)**2/8
    free=bound(row,t,C,gap,J,E)
    return {name:free-u[k] for name,u in U.items()}
def build(l,r,label,depth=0):
    C,U=cell(l,r)
    recs=[]
    for k,t in enumerate((l,r)):
        for m in ([8,32] if depth<3 else [16,64]):
            row=find(t,C,J,cases[label],m)
            gaps=check(row,t,C,J,cases[label],l,r,U,k)
            margin=min(gaps[name]-trial[label][name] for name in U)
            if margin>0:
                recs.append(row)
                break
            if margin<Q('-.04'):break
        if margin<=0:
            assert depth<10,(label,float(l),float(r),{m:float(z) for m,z in gaps.items()})
            mid=(l+r)/2
            return build(l,mid,label,depth+1)+build(mid,r,label,depth+1)
    return [dict(label=label,l=str(l),r=str(r),ends=recs)]
def generate():
    cuts=sorted(set([Q(k,8) for k in range(301*8+4,305*8+5)]+[Q(k)-delay for k in range(310,314)]))
    rows=[]
    for label in cases:
        for l,r in zip(cuts,cuts[1:]):rows+=build(l,r,label)
    Path('cert.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
def verify(records):
    modeBounds={}
    for label,E in cases.items():
        low={k:Q(1000) for k in trial[label]}
        start=Q('301.5');mesh=[]
        for row in records:
            if row['label']!=label:continue
            l,r=Q(row['l']),Q(row['r'])
            assert l==start and l<r and len(row['ends'])==2
            start=r
            C,U=cell(l,r)
            for k,t in enumerate([l,r]):
                gaps=check(row['ends'][k],t,C,J,E,l,r,U,k)
                mesh.append(row['ends'][k]['m'])
                for name in low:low[name]=min(low[name],gaps[name])
        assert start==Q('305.5') and all(x>6 for x in low.values())
        modeBounds[label]={name:float(z*10**6//1)/1e6 for name,z in low.items()}
        print(label,'J',float(J),'cells',len(mesh)//2,'meshes',Counter(mesh),'δ >=',modeBounds[label])
    return modeBounds
if __name__=='__main__':
    if '--build' in sys.argv:generate()
    verify(json.loads(Path('cert.json').read_text()))
