import csv, json
from dyads import *
from dataclasses import dataclass

K=29*36
ix=13*36+27
n=json.load(open('metadata.json'))['north']
w=json.load(open('metadata.json'))['west']
def encode(d,az,mx,my):
    # one shifted center index on each side of the observation
    row=np.floor((d-150)/50).astype(int)
    col=np.floor(az/5).astype(int)
    block=(np.floor(mx/10000).astype(int)+5)*128+np.floor(my/10000).astype(int)+5
    code=np.stack([block*K+(col+j)%36+36*(row+i) for i in [0,1] for j in [0,1]])
    code[:2,(row<0)|(row>=29)]=-1
    code[2:,(row< -1)|(row>=28)]=-1
    return code
def tally(z):
    return np.bincount(np.unique(z[z>=0])%K,minlength=K)
def validate():
    gen=np.random.default_rng(19023)
    full=[]
    for t in range(N):
        length=gen.uniform(755,845,8)
        y=gen.uniform(0,50000,8)
        x=np.arange(8)*11000
        for k,h in enumerate([gen.uniform(130,140,8),gen.uniform(0,180,8)]):
            z=tally(encode(length,h,x,y))
            assert z[ix]==np.sum((h>=130)&(h<140)) and z.sum()==32
            if k==0: assert z[ix]==8
            else:full.append(z.max())
    print('Narrow controls planted 8/8',N,'scrambled reaching 8',sum(j==8 for j in full))
    assert sum(j==8 for j in full)<.005*N
    g=gen.uniform(0,1600,200)
    h=gen.uniform(0,180,200)
    x=gen.uniform(0,190000,200)
    y=gen.uniform(0,190000,200)
    z=tally(encode(g,h,x,y))
    for k in range(K):
        d=150+(k//36)*50
        a=(k%36)*5
        hit=(g>=d-50)&(g<d+50)&((h-a+5)%180<10)
        assert z[k]==len(set(zip(x[hit]//10000,y[hit]//10000)))
def load(tag):
    a=np.genfromtxt('components.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
    a=a[(a['source']==tag)&(a['edge']==0)]
    loc=np.column_stack(((a['lon']-w)*92000,(n-a['lat'])*111000))
    return a,loc
def run(tag,low,high,omit):
    index=np.where((a['D']>=low)&((a['D']<high) if high==240 else (a['D']<=high))&
                   (a['major']<=a['minor']*4)&(a['nearest_m']>=omit))[0]
    xy=loc[index]
    d=a['D'][index]
    i,j=pairs(xy,2500)
    v=vec(xy,i,j,n)
    dist,az,mx,my=v
    s=similar(d,i,j)
    code=encode(*v)
    obs=tally(code[:,s])
    selected=s&(dist>=750)&(dist<850)&(az>=130)&(az<140)
    assert obs[ix]==len(set(zip(mx[selected]//10000,my[selected]//10000)))
    summary.writerow((tag,low,high,omit,len(index),selected.sum(),obs[ix],obs.max(),
                      150+(obs.argmax()//36)*50,obs.argmax()%36*5))
    if low==80 and high==1000 and omit==0:
        for r in np.where(selected)[0]:
            p,q=index[i[r]],index[j[r]]
            b,k=tree.query(loc[[p,q]])
            cross=False
            if k[0]!=k[1] and b.max()<=110:
                error=geo.inv(a['lon'][[p,q]],a['lat'][[p,q]],u['lon'][k],u['lat'][k])[2]
                cross=error.max()<=100
            results.writerow((tag,a['id'][p],a['id'][q],min(a['nearest_m'][[p,q]]),
                    round(dist[r],3),round(az[r],3),round(d[i[r]],2),round(d[j[r]],2),
                    round(n-my[r]/111000,6),round(w+mx[r]/92000,6),int(cross)))
    if tag not in ('gp4','clear4') or omit!=2500:return
    z=(xy[:,0]//20000)*128+xy[:,1]//20000
    order=z.argsort(kind='stable')
    f=np.random.default_rng(44599+low+high)
    distribution=np.empty((2,N,2),int)
    for t in range(N):
        radius=350*np.sqrt(f.random(len(xy)))
        angle=f.uniform(0,2*np.pi,len(xy))
        jxy=xy+radius[:,None]*np.column_stack([np.cos(angle),np.sin(angle)])
        dr=tally(encode(*vec(jxy,i[s],j[s],n)))
        r=np.empty_like(d)
        r[order]=d[np.argsort(z+f.random(len(z)))]
        pr=tally(code[:,similar(r,i,j)])
        distribution[:,t,:]=[[dr[ix],dr.max()],[pr[ix],pr.max()]]
    for t,key in enumerate(('displaced','permuted')):
        h=distribution[t]
        p=(1+(h>=obs[ix]).sum(axis=0))/(1+N)
        row=(tag,low,high,key,obs[ix],h[:,0].mean(),np.quantile(h[:,0],.95),np.median(h[:,1]),
             p[0],p[1],min(1.,(4 if tag=='clear4' else 3)*p[1]))
        print(*row)
        nulls.writerow(row)
validate()
with open('tight.csv','w') as r,open('tight_nulls.csv','w') as v,open('tight_summary.csv','w') as b:
    results,nulls,summary=[csv.writer(t,lineterminator='\n') for t in (r,v,b)]
    results.writerow('source i j nearest_m dist az di dj lat lon union_near_both'.split())
    nulls.writerow('source low high null blocks avg q95 median_max raw_p max_p adjusted_p'.split())
    summary.writerow('source low high omit endpoints target_pairs target_blocks max_blocks max_distance max_angle'.split())
    u,ul=load('union4')
    tree=cKDTree(ul)
    for tag in ['gp4','gp8','union4','union8','other4']:
        a,loc=load(tag)
        for low,high in [(80,1000),(80,240),(240,1000)]:
            for omit in [0,2500,10000]:run(tag,low,high,omit)
    a,loc=load('gp4')
    ok=np.array([int(x['id']) for x in csv.DictReader(open('clearance.csv')) if x['under']=='1'])
    keep=np.isin(a['id'],ok)
    a,loc=a[keep],loc[keep]
    for omit in [0,2500,10000]:run('clear4',80,1000,omit)
